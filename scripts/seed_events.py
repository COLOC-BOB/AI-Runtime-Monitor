#!/usr/bin/env python3
"""
Inject a realistic dataset for MVP validation (post-lot6).
Sends 20 to 40 events via the API (SDK): 2 org_id, 2+ project_id,
multiple days, providers, models, statuses (success/error/timeout/cancelled),
varied error_type, optional fields sometimes absent.
Usage:
  AIRM_BASE_URL=http://localhost:80/api AIRM_API_KEY=secret123 python scripts/seed_events.py
"""
import os
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Allow SDK import without installation
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sdk" / "python"))

from airm_sdk import AIRMClient
from airm_sdk.client import AIRMError

BASE_URL = os.environ.get("AIRM_BASE_URL", "http://localhost:80/api")
API_KEY = os.environ.get("AIRM_API_KEY", "").strip() or None

# Dataset : (org_id, project_id, env, app, timestamp_delta_days, provider, model, operation, status,
#            tokens_in, tokens_out, duration_ms, cost_estimated, error_code, error_type, agent, task_id, metadata)
# timestamp_delta_days = days in the past (0 = today)
EVENTS: list[tuple] = [
    # org_demo / project_demo - varied success
    ("org_demo", "project_demo", "prod", "app-web", -1, "openai", "gpt-4o", "chat.completion", "success", 150, 420, 920, 0.018, None, None, "assistant", "t1", {"env": "prod"}),
    ("org_demo", "project_demo", "prod", "app-web", -1, "openai", "gpt-4o-mini", "chat.completion", "success", 80, 200, 450, 0.002, None, None, None, None, None),
    ("org_demo", "project_demo", "dev", "app-cli", -2, "anthropic", "claude-3-opus", "chat.completion", "success", 500, 1200, 3200, 0.085, None, None, "cli-agent", "t2", {}),
    ("org_demo", "project_demo", "dev", "app-cli", -2, "anthropic", "claude-3-sonnet", "chat.completion", "success", 200, 600, 1100, 0.012, None, None, None, "t3", None),
    ("org_demo", "project_demo", "staging", "app-api", -3, "openai", "gpt-4", "chat.completion", "success", 300, 800, 2100, 0.045, None, None, "api-agent", None, {"version": "2"}),
    ("org_demo", "project_demo", "staging", "app-api", -3, "openai", "gpt-4", "chat.completion", "success", 120, 350, 890, 0.015, None, None, None, "t4", None),
    ("org_demo", "project_demo", "prod", "app-web", -4, "openai", "gpt-4o", "chat.completion", "success", 90, 180, 520, 0.008, None, None, "assistant", "t5", None),
    ("org_demo", "project_demo", "prod", "app-web", -4, "anthropic", "claude-3-haiku", "chat.completion", "success", 60, 150, 380, 0.001, None, None, None, None, None),
    ("org_demo", "project_demo", "dev", "app-cli", -5, "openai", "gpt-4o-mini", "chat.completion", "success", 110, 290, 610, 0.003, None, None, "cli-agent", "t6", {}),
    ("org_demo", "project_demo", "dev", "app-cli", -5, "anthropic", "claude-3-sonnet", "chat.completion", "success", 180, 440, 980, 0.011, None, None, None, "t7", None),
    # org_demo / project_demo - errors
    ("org_demo", "project_demo", "prod", "app-web", -1, "openai", "gpt-4o", "chat.completion", "error", 50, 0, 120, 0, "rate_limit_exceeded", "rate_limit", "assistant", "t8", None),
    ("org_demo", "project_demo", "staging", "app-api", -2, "anthropic", "claude-3-opus", "chat.completion", "error", 200, 0, 5000, 0, "service_unavailable", "provider_error", None, "t9", {}),
    ("org_demo", "project_demo", "dev", "app-cli", -3, "openai", "gpt-4", "chat.completion", "error", 80, 0, 100, 0, "invalid_api_key", "auth_error", "cli-agent", None, None),
    ("org_demo", "project_demo", "prod", "app-web", -4, "openai", "gpt-4o-mini", "chat.completion", "error", 30, 0, 30000, 0, "request_timeout", "timeout", None, "t10", None),
    ("org_demo", "project_demo", "dev", "app-cli", -5, "anthropic", "claude-3-sonnet", "chat.completion", "error", 100, 0, 200, 0, "unknown", "unknown", None, "t11", {}),
    # org_demo / project_demo - timeout and cancelled
    ("org_demo", "project_demo", "staging", "app-api", -2, "openai", "gpt-4", "chat.completion", "timeout", 400, 0, 60000, 0, "timeout", "timeout", "api-agent", "t12", None),
    ("org_demo", "project_demo", "prod", "app-web", -3, "anthropic", "claude-3-opus", "chat.completion", "cancelled", 150, 0, 500, 0, None, None, "assistant", "t13", {"reason": "user_cancel"}),
    ("org_demo", "project_demo", "dev", "app-cli", -4, "openai", "gpt-4o-mini", "chat.completion", "cancelled", 40, 0, 80, 0, None, None, None, None, None),
    # org_demo / project_beta
    ("org_demo", "project_beta", "prod", "app-mobile", -1, "openai", "gpt-4o", "chat.completion", "success", 70, 210, 580, 0.009, None, None, "mobile-agent", "b1", None),
    ("org_demo", "project_beta", "prod", "app-mobile", -2, "anthropic", "claude-3-haiku", "chat.completion", "success", 45, 120, 310, 0.0008, None, None, None, "b2", {}),
    ("org_demo", "project_beta", "dev", "app-mobile", -3, "openai", "gpt-4o-mini", "chat.completion", "error", 20, 0, 150, 0, "rate_limit", "rate_limit", None, "b3", None),
    ("org_demo", "project_beta", "prod", "app-mobile", -4, "openai", "gpt-4o", "chat.completion", "success", 130, 380, 950, 0.016, None, None, "mobile-agent", "b4", None),
    ("org_demo", "project_beta", "staging", "app-mobile", -5, "anthropic", "claude-3-sonnet", "chat.completion", "success", 95, 260, 720, 0.007, None, None, None, "b5", None),
    # org_acme / project_acme
    ("org_acme", "project_acme", "prod", "acme-chat", -1, "openai", "gpt-4", "chat.completion", "success", 220, 550, 1400, 0.032, None, None, "acme-bot", "a1", {"team": "platform"}),
    ("org_acme", "project_acme", "prod", "acme-chat", -1, "anthropic", "claude-3-opus", "chat.completion", "success", 350, 900, 2800, 0.078, None, None, "acme-bot", "a2", None),
    ("org_acme", "project_acme", "dev", "acme-chat", -2, "openai", "gpt-4o-mini", "chat.completion", "success", 88, 240, 490, 0.004, None, None, None, "a3", {}),
    ("org_acme", "project_acme", "dev", "acme-chat", -2, "openai", "gpt-4o", "chat.completion", "error", 100, 0, 8000, 0, "context_length_exceeded", "provider_error", "acme-bot", "a4", None),
    ("org_acme", "project_acme", "staging", "acme-chat", -3, "anthropic", "claude-3-sonnet", "chat.completion", "success", 160, 420, 1050, 0.013, None, None, None, "a5", None),
    ("org_acme", "project_acme", "staging", "acme-chat", -3, "openai", "gpt-4", "chat.completion", "timeout", 500, 0, 65000, 0, "timeout", "timeout", "acme-bot", "a6", {}),
    ("org_acme", "project_acme", "prod", "acme-chat", -4, "openai", "gpt-4o", "chat.completion", "success", 140, 360, 880, 0.014, None, None, "acme-bot", "a7", None),
    ("org_acme", "project_acme", "prod", "acme-chat", -5, "anthropic", "claude-3-haiku", "chat.completion", "success", 55, 140, 350, 0.001, None, None, None, "a8", None),
    ("org_acme", "project_acme", "dev", "acme-chat", -5, "openai", "gpt-4o-mini", "chat.completion", "cancelled", 60, 0, 200, 0, None, None, None, "a9", None),
    ("org_acme", "project_acme", "prod", "acme-chat", -6, "openai", "gpt-4", "chat.completion", "error", 90, 0, 150, 0, "network_error", "network_error", "acme-bot", "a10", {}),
]


def main() -> int:
    base = BASE_URL.rstrip("/")
    api_key = API_KEY
    print(f"Base URL: {base}")
    print(f"API Key: {'(set)' if api_key else '(not set)'}")
    print()

    now = datetime.now(timezone.utc)
    ok = 0
    err = 0

    for t in EVENTS:
        org_id, project_id, env, app, delta_days, provider, model, operation, status = t[:9]
        tokens_in, tokens_out, duration_ms, cost_estimated, error_code, error_type, agent, task_id, metadata = t[9:]
        ts = now + timedelta(days=delta_days)
        client = AIRMClient(
            base_url=base,
            org_id=org_id,
            project_id=project_id,
            environment=env,
            app=app,
            api_key=api_key,
        )
        try:
            client.send_event(
                provider=provider,
                model=model,
                operation=operation,
                status=status,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                duration_ms=duration_ms,
                cost_estimated=cost_estimated if cost_estimated is not None else None,
                error_code=error_code,
                error_type=error_type,
                agent=agent,
                task_id=task_id,
                metadata=metadata,
                timestamp=ts,
            )
            ok += 1
        except AIRMError as e:
            err += 1
            if err == 1 and e.body:
                print(f"  Detail (first error): {e.body[:500]}", file=sys.stderr)
            print(f"  Error: {e} (status={e.status_code})", file=sys.stderr)

    print(f"Summary: {ok} events sent, {err} errors.")
    if err > 0:
        print("  Tip: if 500, run migration: docker compose run --rm backend alembic upgrade head", file=sys.stderr)
    return 0 if err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
