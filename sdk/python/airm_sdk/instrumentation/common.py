"""
Socle commun d'instrumentation (lot14).
Envoi vers POST /ingest/llm et construction du payload normalisé.
Tous les wrappers (OpenAI, Anthropic, etc.) convergent vers ce schéma.
"""
import json
import logging
import urllib.error
import urllib.request
from typing import Any

logger = logging.getLogger(__name__)

# Status and error types aligned with backend schema
STATUS_SUCCESS = "success"
STATUS_ERROR = "error"
STATUS_TIMEOUT = "timeout"
STATUS_CANCELLED = "cancelled"


def normalize_message(msg: Any) -> dict[str, Any]:
    """
    Normalise un message (dict ou objet avec role/content) en dict ingest.
    """
    if hasattr(msg, "model_dump"):
        d = msg.model_dump()
    elif isinstance(msg, dict):
        d = dict(msg)
    else:
        d = {
            "role": getattr(msg, "role", "user"),
            "content": getattr(msg, "content", "") or "",
        }
    return {
        "role": d.get("role", "user"),
        "content": d.get("content", "") or "",
        "tool_name": d.get("tool_name"),
        "tool_arguments": d.get("tool_arguments"),
    }


def normalize_messages(messages: list[Any]) -> list[dict[str, Any]]:
    """Convertit une liste de messages (n'importe quel SDK) en liste pour le schéma ingest."""
    return [normalize_message(m) for m in messages]


def build_ingest_payload(
    *,
    provider: str,
    model: str,
    operation: str = "chat.completion",
    messages: list[dict[str, Any]],
    completion: dict[str, Any],
    tokens_in: int | None = None,
    tokens_out: int | None = None,
    duration_ms: int | None = None,
    status: str = STATUS_SUCCESS,
    cost_estimated: float | None = None,
    error_code: str | None = None,
    error_type: str | None = None,
    metadata: dict[str, Any] | None = None,
    trace_name: str | None = None,
    span_name: str | None = None,
) -> dict[str, Any]:
    """
    Construit le payload normalisé pour POST /ingest/llm.
    completion doit contenir au minimum : response (str), et optionnellement
    prompt_tokens, completion_tokens, total_tokens, finish_reason.
    """
    if not messages:
        messages = [{"role": "user", "content": ""}]
    trace_name = trace_name or "ingest_llm"
    span_name = span_name or "chat.completion"
    tokens_in = tokens_in if tokens_in is not None else completion.get("prompt_tokens")
    tokens_out = tokens_out if tokens_out is not None else completion.get("completion_tokens")
    return {
        "trace": {"trace_id": None, "name": trace_name, "metadata": {}},
        "span": {
            "span_id": None,
            "parent_span_id": None,
            "type": "llm_call",
            "name": span_name,
            "metadata": {},
        },
        "llm": {
            "provider": provider,
            "model": str(model),
            "operation": operation,
            "messages": messages,
            "completion": {
                "response": completion.get("response", "") or "",
                "prompt_tokens": completion.get("prompt_tokens"),
                "completion_tokens": completion.get("completion_tokens"),
                "total_tokens": completion.get("total_tokens"),
                "finish_reason": completion.get("finish_reason"),
            },
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "cost_estimated": cost_estimated,
            "duration_ms": duration_ms,
            "status": status,
            "error_code": error_code,
            "error_type": error_type,
            "metadata": dict(metadata) if metadata else {},
        },
    }


def send_ingest_safe(base_url: str, api_key: str, payload: dict[str, Any]) -> None:
    """
    Envoie le payload vers POST /ingest/llm.
    En cas d'échec (réseau, 4xx/5xx), log uniquement ; ne lève jamais.
    Ne doit pas interrompre la réponse du provider LLM.
    """
    url = f"{base_url.rstrip('/')}/ingest/llm"
    data = json.dumps(payload).encode("utf-8")
    headers: dict[str, str] = {"Content-Type": "application/json", "X-API-Key": api_key}
    try:
        req = urllib.request.Request(url, data=data, method="POST", headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status >= 300:
                logger.warning("AIRM ingest: HTTP %s", resp.status)
    except urllib.error.HTTPError as e:
        logger.warning("AIRM ingest: %s %s", e.code, e.reason)
    except urllib.error.URLError as e:
        logger.warning("AIRM ingest: %s", e.reason)
    except Exception as e:
        logger.warning("AIRM ingest: %s", e)
