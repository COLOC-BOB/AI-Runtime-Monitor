"""
Instrumentation OpenAI (lot7 + lot13 + lot14).
- instrument_openai(...) : patch global -> POST /events (lot7).
- wrap_openai(client, base_url, api_key) : client wrapper -> POST /ingest/llm (lot13/14).
"""
import logging
import time
from typing import Any

from airm_sdk.client import AIRMClient
from airm_sdk.instrumentation.common import (
    build_ingest_payload,
    normalize_messages,
    send_ingest_safe,
    STATUS_SUCCESS,
)

logger = logging.getLogger(__name__)

_OPENAI_PATCHED = False


def _send_event_safe(
    client: AIRMClient,
    *,
    provider: str = "openai",
    model: str,
    operation: str = "chat.completion",
    status: str,
    tokens_in: int | None = None,
    tokens_out: int | None = None,
    duration_ms: int | None = None,
    cost_estimated: float | None = None,
    agent: str | None = None,
    error_code: str | None = None,
    error_type: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Envoie un événement vers POST /events (lot7) ; en cas d'échec, log uniquement."""
    try:
        client.send_event(
            provider=provider,
            model=model,
            operation=operation,
            status=status,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=duration_ms,
            cost_estimated=cost_estimated,
            agent=agent,
            error_code=error_code,
            error_type=error_type,
            metadata=metadata,
        )
    except Exception as e:
        logger.warning("AIRM: envoi événement ignoré: %s", e)


def _classify_error(exc: BaseException) -> tuple[str, str | None]:
    """Retourne (status, error_type) pour une exception donnée."""
    s = str(exc).lower()
    if "timeout" in s or isinstance(exc, TimeoutError):
        return "timeout", "timeout"
    if "rate" in s and "limit" in s:
        return "error", "rate_limit"
    if "auth" in s or "api_key" in s or "401" in s:
        return "error", "auth_error"
    if "network" in s or "connection" in s:
        return "error", "network_error"
    return "error", "unknown"


def instrument_openai(
    base_url: str,
    org_id: str,
    project_id: str,
    environment: str | None = None,
    app: str | None = None,
    api_key: str | None = None,
    agent: str | None = None,
    default_metadata: dict[str, Any] | None = None,
) -> None:
    """
    Active l'instrumentation globale (patch) des appels OpenAI chat.completions.create.
    Envoie vers POST /events (lot7). Ne pas appeler plusieurs fois (idempotent).
    """
    global _OPENAI_PATCHED
    if _OPENAI_PATCHED:
        return
    try:
        from openai.resources import chat
        completions_module = chat.completions
    except ImportError as e:
        raise ImportError(
            "openai package requis pour instrument_openai ; installez avec: pip install openai"
        ) from e

    Completions = getattr(completions_module, "Completions", None)
    if Completions is None:
        raise RuntimeError("openai.resources.chat.completions.Completions introuvable (version SDK ?)")

    original_create = Completions.create
    if getattr(original_create, "_airm_patched", False):
        _OPENAI_PATCHED = True
        return

    airm_client = AIRMClient(
        base_url=base_url,
        org_id=org_id,
        project_id=project_id,
        environment=environment,
        app=app,
        api_key=api_key,
    )
    meta_base = dict(default_metadata) if default_metadata else {}

    def patched_create(self: Any, *args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        request_model = kwargs.get("model")
        model_for_error = str(request_model) if request_model is not None else "unknown"
        try:
            response = original_create(self, *args, **kwargs)
        except BaseException as exc:
            duration_ms = int((time.perf_counter() - start) * 1000)
            status, error_type = _classify_error(exc)
            _send_event_safe(
                airm_client,
                model=model_for_error,
                status=status,
                duration_ms=duration_ms,
                agent=agent,
                error_code=type(exc).__name__,
                error_type=error_type,
                metadata=meta_base,
            )
            raise
        duration_ms = int((time.perf_counter() - start) * 1000)
        model = getattr(response, "model", None) or model_for_error
        usage = getattr(response, "usage", None)
        tokens_in = getattr(usage, "prompt_tokens", None) if usage else None
        tokens_out = getattr(usage, "completion_tokens", None) if usage else None
        meta = dict(meta_base)
        if hasattr(response, "id") and response.id:
            meta["openai_id"] = response.id
        _send_event_safe(
            airm_client,
            model=model,
            status="success",
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=duration_ms,
            agent=agent,
            metadata=meta or None,
        )
        return response

    patched_create._airm_patched = True
    Completions.create = patched_create
    _OPENAI_PATCHED = True


def wrap_openai(
    client: Any,
    base_url: str,
    api_key: str,
) -> Any:
    """
    Retourne un client OpenAI instrumenté : chat.completions.create (stream=False)
    est envoyé automatiquement vers POST /ingest/llm.
    - stream=True : appel exécuté normalement, pas d'envoi vers AIRM (log uniquement).
    - Erreur provider : relancée telle quelle.
    - Erreur envoi AIRM après succès provider : log uniquement, réponse inchangée.
    """
    base_url = base_url.rstrip("/")
    real_chat = client.chat

    class _CompletionsWrapper:
        def __init__(self) -> None:
            self._real = real_chat.completions

        def __getattr__(self, name: str) -> Any:
            return getattr(self._real, name)

        def create(self, *args: Any, **kwargs: Any) -> Any:
            stream = kwargs.get("stream") is True
            if stream:
                logger.debug("AIRM: streaming non supporté pour l'ingestion, appel non instrumenté")
                return self._real.create(*args, **kwargs)

            start = time.perf_counter()
            response = self._real.create(*args, **kwargs)
            duration_ms = int((time.perf_counter() - start) * 1000)

            try:
                messages = kwargs.get("messages", [])
                model = getattr(response, "model", None) or kwargs.get("model", "unknown")
                usage = getattr(response, "usage", None)
                prompt_tokens = getattr(usage, "prompt_tokens", None) if usage else None
                completion_tokens = getattr(usage, "completion_tokens", None) if usage else None
                total_tokens = getattr(usage, "total_tokens", None) if usage else None
                choice = response.choices[0] if response.choices else None
                message = getattr(choice, "message", None) if choice else None
                content = getattr(message, "content", None) if message else None
                finish_reason = getattr(choice, "finish_reason", None) if choice else None

                payload = build_ingest_payload(
                    provider="openai",
                    model=str(model),
                    operation="chat.completion",
                    messages=normalize_messages(messages),
                    completion={
                        "response": (content or ""),
                        "prompt_tokens": prompt_tokens,
                        "completion_tokens": completion_tokens,
                        "total_tokens": total_tokens,
                        "finish_reason": finish_reason,
                    },
                    tokens_in=prompt_tokens,
                    tokens_out=completion_tokens,
                    duration_ms=duration_ms,
                    status=STATUS_SUCCESS,
                    trace_name="openai_chat",
                    span_name="chat.completion",
                    metadata=({"openai_id": response.id} if getattr(response, "id", None) else {}),
                )
                send_ingest_safe(base_url, api_key, payload)
            except Exception as e:
                logger.warning("AIRM ingest build/send: %s", e)
            return response

    class _ChatWrapper:
        def __getattr__(self, name: str) -> Any:
            if name == "completions":
                return _CompletionsWrapper()
            return getattr(real_chat, name)

    class _WrappedClient:
        def __getattr__(self, name: str) -> Any:
            if name == "chat":
                return _ChatWrapper()
            return getattr(client, name)

    return _WrappedClient()


def auto_instrument_openai(base_url: str, api_key: str) -> None:
    """
    Patch global OpenAI : tous les appels chat.completions.create (non-streaming)
    sont envoyés vers POST /ingest/llm. Nécessite une clé multi-tenant.
    Limité : un seul base_url/api_key pour tout le process.
    """
    try:
        from openai.resources.chat import completions
        Completions = getattr(completions, "Completions", None)
    except ImportError as e:
        raise ImportError("openai requis: pip install openai") from e
    if Completions is None:
        raise RuntimeError("OpenAI Completions introuvable")

    original_create = Completions.create
    if getattr(original_create, "_airm_ingest_patched", False):
        return

    def patched(self: Any, *args: Any, **kwargs: Any) -> Any:
        if kwargs.get("stream") is True:
            logger.debug("AIRM: streaming non supporté, appel non instrumenté")
            return original_create(self, *args, **kwargs)
        start = time.perf_counter()
        response = original_create(self, *args, **kwargs)
        duration_ms = int((time.perf_counter() - start) * 1000)
        try:
            messages = kwargs.get("messages", [])
            model = getattr(response, "model", None) or kwargs.get("model", "unknown")
            usage = getattr(response, "usage", None)
            prompt_tokens = getattr(usage, "prompt_tokens", None) if usage else None
            completion_tokens = getattr(usage, "completion_tokens", None) if usage else None
            total_tokens = getattr(usage, "total_tokens", None) if usage else None
            choice = response.choices[0] if response.choices else None
            message = getattr(choice, "message", None) if choice else None
            content = getattr(message, "content", None) if message else None
            finish_reason = getattr(choice, "finish_reason", None) if choice else None
            payload = build_ingest_payload(
                provider="openai",
                model=str(model),
                operation="chat.completion",
                messages=normalize_messages(messages),
                completion={
                    "response": (content or ""),
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens,
                    "finish_reason": finish_reason,
                },
                tokens_in=prompt_tokens,
                tokens_out=completion_tokens,
                duration_ms=duration_ms,
                status=STATUS_SUCCESS,
                trace_name="openai_chat",
                span_name="chat.completion",
                metadata={},
            )
            send_ingest_safe(base_url, api_key, payload)
        except Exception as e:
            logger.warning("AIRM ingest: %s", e)
        return response

    patched._airm_ingest_patched = True
    Completions.create = patched
