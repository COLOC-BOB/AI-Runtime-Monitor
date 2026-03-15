# AI Runtime Monitor

[![CI](https://github.com/COLOC-BOB/ai-runtime-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/COLOC-BOB/ai-runtime-monitor/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://github.com/COLOC-BOB/ai-runtime-monitor)

Self-hosted observability platform for LLM applications.

Monitor prompts, traces, latency, errors and cost in real time.

![Dashboard](docs/images/dashboard.png)

## Why

LLM applications are difficult to debug.

AI Runtime Monitor provides:

- **full trace visibility** — spans, parent/child, timeline
- **prompt / response inspection** — stored per span (with privacy controls)
- **latency monitoring** — duration and status per call
- **cost tracking** — token usage and estimated cost
- **reproducible runs** — trace and span IDs for debugging

## Features

- LLM **traces and span timeline**
- **Prompt inspection** (messages + completion per span)
- **Analytics dashboard** — by model, provider, status, timeseries
- **Python SDK** — instrumentation and trace/span API
- **Self-host** — Docker Compose, PostgreSQL
- **Enterprise-ready** — optional admin, multi-org, API keys

## Architecture

```
LLM App
  ↓
AI Runtime Monitor SDK
  ↓
Ingestion API (POST /events, POST /traces, …)
  ↓
PostgreSQL
  ↓
Web UI (Dashboard, Traces, Admin)
```

## Quick start

```bash
git clone https://github.com/COLOC-BOB/ai-runtime-monitor.git
cd ai-runtime-monitor
cp .env.example .env
# Edit .env: set POSTGRES_PASSWORD (required).

docker compose up -d
```

Open: **http://localhost**

Create a project and API key (one-time):

```bash
docker compose run --rm backend python scripts/bootstrap_tenant.py org_demo project_demo
```

Copy the printed API key and use it in the SDK or as `X-API-Key` header.

## Example instrumentation

```python
from airm_sdk import AIRMClient

client = AIRMClient(
    base_url="http://localhost/api",
    org_id="org_demo",
    project_id="project_demo",
    api_key="airm_...",  # from bootstrap_tenant.py
)

with client.trace("generate_answer"):
    result = llm.generate(prompt)
    print(result)
```

Then open AI Runtime Monitor → **Traces** and inspect the run.

A full example app is in [examples/simple_llm_app/](examples/simple_llm_app/).

## Documentation

| Doc | Description |
|-----|-------------|
| [Concepts](docs/CONCEPTS.md) | Trace, span, event, project, organization |
| [Installation](docs/installation.md) | Install and run (Docker, migrations, bootstrap) |
| [Configuration](docs/configuration.md) | Environment variables |
| [Architecture](docs/architecture.md) | Components and data flow |
| [Ingestion](docs/ingestion.md) | API keys, events, multi-tenant |
| [Traces](docs/traces.md) | Traces and spans model |
| [SDK](docs/sdk.md) | Python SDK usage and instrumentation |
| [Deployment](docs/deployment.md) | Production / VPS deployment |
| [Testing](docs/testing.md) | How to test the system |

## Editions

- **Community Edition** — Core observability: traces, spans, dashboard, SDK, self-host.
- **Enterprise Edition** (optional) — Admin UI, organizations, projects, API keys, capture policy.

The backend can run in community-only mode (no admin routes). The UI adapts and hides enterprise features when unavailable.

## License

MIT — see [LICENSE](LICENSE).
