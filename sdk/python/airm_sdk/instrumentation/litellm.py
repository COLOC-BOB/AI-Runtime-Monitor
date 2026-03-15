"""
Instrumentation LiteLLM (lot14) - best-effort.
litellm.completion() retourne souvent un objet de type OpenAI (choices, usage).
wrap_litellm() patch litellm.completion pour envoyer vers POST /ingest/llm
quand la réponse a une structure compatible (choices[0].message, usage).
Sinon : pas d'envoi, pas d'erreur.
"""
import logging
import time
from typing import Any

from airm_sdk.instrumentation.common import (
    build_ingest_payload,
    normalize_messages,
    send_ingest_safe,
    STATUS_SUCCESS,
)

logger = logging.getLogger(__name__)

_LITELLM_PATCHED = False


def wrap_litellm(base_url: str, api_key: str) -> None:
    """
    Patch global litellm.completion : les appels non-streaming dont la réponse
    est de forme OpenAI (choices[0].message, usage) sont envoyés vers POST /ingest/llm.
    Les autres modèles/réponses ne sont pas instrumentés (pas d'erreur).
    """
    global _LITELLM_PATCHED
    if _LITELLM_PATCHED:
        return
    try:
        import litellm
        _original_completion = litellm.completion
    except ImportError as e:
        raise ImportError("litellm requis: pip install litellm") from e

    if getattr(_original_completion, "_airm_patched", False):
        _LITELLM_PATCHED = True
        return

    def patched_completion(*args: Any, **kwargs: Any) -> Any:
        stream = kwargs.get("stream") is True
        if stream:
            logger.debug("AIRM: LiteLLM streaming non supporté, appel non instrumenté")
            return _original_completion(*args, **kwargs)

        start = time.perf_counter()
        response = _original_completion(*args, **kwargs)
        duration_ms = int((time.perf_counter() - start) * 1000)

        try:
            if not hasattr(response, "choices") or not response.choices:
                logger.debug("AIRM: réponse LiteLLM sans choices, non instrumenté")
                return response
            choice = response.choices[0]
            message = getattr(choice, "message", None)
            if message is None:
                return response
            content = getattr(message, "content", None) or ""
            usage = getattr(response, "usage", None)
            prompt_tokens = getattr(usage, "prompt_tokens", None) if usage else None
            completion_tokens = getattr(usage, "completion_tokens", None) if usage else None
            total_tokens = getattr(usage, "total_tokens", None) if usage else None
            model = getattr(response, "model", None) or kwargs.get("model", "unknown")
            finish_reason = getattr(choice, "finish_reason", None)

            messages = kwargs.get("messages", [])
            payload = build_ingest_payload(
                provider="litellm",
                model=str(model),
                operation="completion",
                messages=normalize_messages(messages),
                completion={
                    "response": content or "",
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens,
                    "finish_reason": finish_reason,
                },
                tokens_in=prompt_tokens,
                tokens_out=completion_tokens,
                duration_ms=duration_ms,
                status=STATUS_SUCCESS,
                trace_name="litellm_completion",
                span_name="completion",
                metadata={},
            )
            send_ingest_safe(base_url, api_key, payload)
        except Exception as e:
            logger.warning("AIRM ingest LiteLLM: %s", e)
        return response

    patched_completion._airm_patched = True
    litellm.completion = patched_completion
    _LITELLM_PATCHED = True
