"""
Client SDK - Envoi d'événements LLM vers POST /events.
"""
import json
import urllib.error
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any


class AIRMError(Exception):
    """Erreur renvoyée lorsque l'API ne répond pas 2xx."""

    def __init__(self, message: str, status_code: int | None = None, body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class AIRMClient:
    """
    Client minimal pour émettre des événements LLM vers l'API AI Runtime Monitor.
    Configuration : base_url, org_id, project_id, environment, app.
    Méthode principale : send_event() pour envoyer un événement.
    """

    def __init__(
        self,
        base_url: str,
        org_id: str,
        project_id: str,
        environment: str | None = None,
        app: str | None = None,
        schema_version: str = "1.0",
        api_key: str | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.org_id = org_id
        self.project_id = project_id
        self.environment = environment
        self.app = app
        self.schema_version = schema_version
        self.api_key = api_key

    def send_event(
        self,
        provider: str,
        model: str,
        operation: str,
        status: str,
        tokens_in: int | None = None,
        tokens_out: int | None = None,
        duration_ms: int | None = None,
        cost_estimated: float | None = None,
        agent: str | None = None,
        task_id: str | None = None,
        error_code: str | None = None,
        error_type: str | None = None,
        metadata: dict[str, Any] | None = None,
        timestamp: datetime | None = None,
        trace_id: str | None = None,
        span_id: str | None = None,
    ) -> None:
        """
        Envoie un événement LLM vers POST /events.
        status : success | error | timeout | cancelled (normalisé lot6).
        trace_id/span_id optionnels (lot9) pour lier l'événement à une trace/span.
        Lève AIRMError si l'API ne répond pas 2xx.
        """
        payload = self.build_event(
            provider=provider,
            model=model,
            operation=operation,
            status=status,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            duration_ms=duration_ms,
            cost_estimated=cost_estimated,
            agent=agent,
            task_id=task_id,
            error_code=error_code,
            error_type=error_type,
            metadata=metadata,
            timestamp=timestamp,
            trace_id=trace_id,
            span_id=span_id,
        )
        self._post_events(payload)

    def build_event(
        self,
        provider: str,
        model: str,
        operation: str,
        status: str,
        tokens_in: int | None = None,
        tokens_out: int | None = None,
        duration_ms: int | None = None,
        cost_estimated: float | None = None,
        agent: str | None = None,
        task_id: str | None = None,
        error_code: str | None = None,
        error_type: str | None = None,
        metadata: dict[str, Any] | None = None,
        timestamp: datetime | None = None,
        trace_id: str | None = None,
        span_id: str | None = None,
    ) -> dict[str, Any]:
        """
        Construit un payload compatible POST /events.
        status : success | error | timeout | cancelled. trace_id/span_id optionnels (lot9).
        """
        ts = timestamp or datetime.now(timezone.utc)
        payload = {
            "schema_version": self.schema_version,
            "timestamp": ts.isoformat(),
            "org_id": self.org_id,
            "project_id": self.project_id,
            "environment": self.environment,
            "app": self.app,
            "agent": agent,
            "task_id": task_id,
            "provider": provider,
            "model": model,
            "operation": operation,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "duration_ms": duration_ms,
            "status": status,
            "cost_estimated": cost_estimated,
            "error_code": error_code,
            "error_type": error_type,
            "metadata": metadata,
            "trace_id": trace_id,
            "span_id": span_id,
        }
        return payload

    def _request(self, method: str, path: str, json_body: dict[str, Any] | None = None) -> dict[str, Any]:
        """Effectue une requête HTTP vers l'API ; retourne le JSON ou lève AIRMError."""
        url = f"{self.base_url}{path}"
        data = json.dumps(json_body).encode("utf-8") if json_body else None
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                if 200 <= resp.status < 300:
                    return json.loads(body) if body.strip() else {}
                raise AIRMError(f"API returned {resp.status}", status_code=resp.status, body=body)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace") if e.fp else ""
            raise AIRMError(f"API returned {e.code}: {e.reason}", status_code=e.code, body=body) from e
        except urllib.error.URLError as e:
            raise AIRMError(f"Request failed: {e.reason}") from e

    def start_trace(self, name: str, metadata: dict[str, Any] | None = None) -> str:
        """
        Démarre une trace (lot9). Nécessite une clé API multi-tenant.
        Retourne trace_id.
        """
        out = self._request("POST", "/traces", {"name": name, "metadata": metadata})
        return out["trace_id"]

    def start_span(
        self,
        trace_id: str,
        type_: str,
        name: str,
        parent_span_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """
        Crée un span dans une trace (lot9). Types documentés : llm_call, tool_call, chain_step, user_input, output.
        Retourne span_id.
        """
        body: dict[str, Any] = {"type": type_, "name": name}
        if parent_span_id is not None:
            body["parent_span_id"] = parent_span_id
        if metadata is not None:
            body["metadata"] = metadata
        out = self._request("POST", f"/traces/{trace_id}/spans", body)
        return out["span_id"]

    def end_span(self, span_id: str) -> None:
        """Termine un span (lot9)."""
        self._request("POST", f"/spans/{span_id}/end")

    def end_trace(self, trace_id: str) -> None:
        """Termine une trace (lot9)."""
        self._request("POST", f"/traces/{trace_id}/end")

    @contextmanager
    def trace(self, name: str, metadata: dict[str, Any] | None = None):
        """
        Context manager: start a trace on enter, end it on exit.
        Yields the trace_id for use with start_span / send_event.
        """
        trace_id = self.start_trace(name, metadata=metadata)
        try:
            yield trace_id
        finally:
            self.end_trace(trace_id)

    def log_llm_call(
        self,
        span_id: str,
        messages: list[dict[str, Any]],
        response: str,
        model: str,
        prompt_tokens: int | None = None,
        completion_tokens: int | None = None,
        total_tokens: int | None = None,
        finish_reason: str | None = None,
    ) -> None:
        """
        Enregistre un appel LLM pour un span (lot10) : messages envoyés + réponse du modèle.
        messages : liste de dicts avec au minimum role et content (ex. {"role": "user", "content": "..."}).
        Appelle POST /spans/{span_id}/llm.
        La politique de capture (contenu stocké, redacté ou non stocké) est définie côté serveur par projet (lot11).
        """
        completion: dict[str, Any] = {
            "model": model,
            "response": response,
        }
        if prompt_tokens is not None:
            completion["prompt_tokens"] = prompt_tokens
        if completion_tokens is not None:
            completion["completion_tokens"] = completion_tokens
        if total_tokens is not None:
            completion["total_tokens"] = total_tokens
        if finish_reason is not None:
            completion["finish_reason"] = finish_reason
        self._request("POST", f"/spans/{span_id}/llm", {"messages": messages, "completion": completion})

    def _post_events(self, payload: dict[str, Any]) -> None:
        url = f"{self.base_url}/events"
        data = json.dumps(payload).encode("utf-8")
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        req = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    return
                body = resp.read().decode("utf-8", errors="replace")
                raise AIRMError(
                    f"API returned {resp.status}",
                    status_code=resp.status,
                    body=body,
                )
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace") if e.fp else None
            raise AIRMError(
                f"API returned {e.code}: {e.reason}",
                status_code=e.code,
                body=body,
            ) from e
        except urllib.error.URLError as e:
            raise AIRMError(f"Request failed: {e.reason}") from e
