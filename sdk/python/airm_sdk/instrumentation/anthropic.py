"""
Instrumentation Anthropic (lot14).
wrap_anthropic(client, base_url, api_key) : client wrapper -> POST /ingest/llm.
Support minimal : messages.create en mode non-streaming uniquement.
"""
import logging
import time
from typing import Any

from airm_sdk.instrumentation.common import (
    build_ingest_payload,
    normalize_message,
    send_ingest_safe,
    STATUS_SUCCESS,
)

logger = logging.getLogger(__name__)


def _anthropic_messages_from_request(
    messages: list[Any] | None = None,
    system: str | list[Any] | None = None,
) -> list[dict[str, Any]]:
    """Construit la liste messages pour ingest à partir des args Anthropic."""
    out: list[dict[str, Any]] = []
    if system is not None:
        if isinstance(system, str):
            out.append({"role": "system", "content": system})
        elif isinstance(system, list):
            for s in system:
                if hasattr(s, "model_dump"):
                    d = s.model_dump()
                elif isinstance(s, dict):
                    d = dict(s)
                else:
                    d = {}
                content = d.get("text", d.get("content", getattr(s, "text", getattr(s, "content", str(s)))))
                out.append({"role": "system", "content": content or ""})
        else:
            out.append({"role": "system", "content": str(system)})
    for m in messages or []:
        out.append(normalize_message(m))
    if not out:
        out = [{"role": "user", "content": ""}]
    return out


def _extract_response_text(content: Any) -> str:
    """Extrait le texte de la réponse Anthropic (content = liste de blocs)."""
    if not content:
        return ""
    for block in content:
        if hasattr(block, "type") and getattr(block, "type") == "text":
            return getattr(block, "text", "") or ""
        if isinstance(block, dict) and block.get("type") == "text":
            return block.get("text", "") or ""
    return ""


def wrap_anthropic(
    client: Any,
    base_url: str,
    api_key: str,
) -> Any:
    """
    Retourne un client Anthropic instrumenté : messages.create (stream=False)
    est envoyé automatiquement vers POST /ingest/llm.
    - stream=True : pas d'envoi vers AIRM (log uniquement).
    - Erreur provider : relancée telle quelle.
    - Erreur envoi AIRM après succès : log uniquement.
    """
    base_url = base_url.rstrip("/")
    real_messages = client.messages

    class _MessagesWrapper:
        def __getattr__(self, name: str) -> Any:
            return getattr(real_messages, name)

        def create(self, *args: Any, **kwargs: Any) -> Any:
            stream = kwargs.get("stream") is True
            if stream:
                logger.debug("AIRM: Anthropic streaming non supporté, appel non instrumenté")
                return real_messages.create(*args, **kwargs)

            start = time.perf_counter()
            response = real_messages.create(*args, **kwargs)
            duration_ms = int((time.perf_counter() - start) * 1000)

            try:
                model = getattr(response, "model", None) or kwargs.get("model", "unknown")
                content = getattr(response, "content", None) or []
                response_text = _extract_response_text(content)
                usage = getattr(response, "usage", None)
                input_tokens = getattr(usage, "input_tokens", None) if usage else None
                output_tokens = getattr(usage, "output_tokens", None) if usage else None
                stop_reason = getattr(response, "stop_reason", None)

                messages_ingest = _anthropic_messages_from_request(
                    messages=kwargs.get("messages"),
                    system=kwargs.get("system"),
                )

                payload = build_ingest_payload(
                    provider="anthropic",
                    model=str(model),
                    operation="messages.create",
                    messages=messages_ingest,
                    completion={
                        "response": response_text,
                        "prompt_tokens": input_tokens,
                        "completion_tokens": output_tokens,
                        "total_tokens": (input_tokens + output_tokens) if (input_tokens is not None and output_tokens is not None) else None,
                        "finish_reason": stop_reason,
                    },
                    tokens_in=input_tokens,
                    tokens_out=output_tokens,
                    duration_ms=duration_ms,
                    status=STATUS_SUCCESS,
                    trace_name="anthropic_messages",
                    span_name="messages.create",
                    metadata=({"anthropic_id": response.id} if getattr(response, "id", None) else {}),
                )
                send_ingest_safe(base_url, api_key, payload)
            except Exception as e:
                logger.warning("AIRM ingest Anthropic build/send: %s", e)
            return response

    class _WrappedClient:
        def __getattr__(self, name: str) -> Any:
            if name == "messages":
                return _MessagesWrapper()
            return getattr(client, name)

    return _WrappedClient()
