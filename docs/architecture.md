# System architecture

AI Runtime Monitor is a self-hosted observability layer for LLM applications. It consists of three main components.

## Components

### Backend (`backend/`)

- **Stack**: FastAPI (Python), SQLAlchemy, PostgreSQL.
- **Responsibilities**:
  - Ingestion API: accept LLM events and traces (multi-tenant via API keys).
  - Trace and span management: create and query traces/spans.
  - Analytics: summary, by-model, by-provider, by-status, timeseries.
  - Admin API: organizations, projects, API keys, capture policy (protected by admin key).
- **Database**: PostgreSQL; schema includes `organizations`, `projects`, `api_keys`, `traces`, `spans`, `llm_events`, `llm_messages`, `llm_completions`.

### Frontend (`frontend/`)

- **Stack**: Next.js 14, React, vanilla CSS.
- **Responsibilities**:
  - Dashboard: analytics filters, KPI cards, tables (by model, provider, status), daily series.
  - Traces: list traces, trace detail with timeline and spans.
  - Admin: organizations, projects, capture policy, API key creation and revoke.
- **Layout**: Sidebar (Dashboard, Traces, Admin), top bar (breadcrumb, page title, dark mode).

### Python SDK (`sdk/python/`)

- **Responsibilities**:
  - Send events to `POST /events` and use trace/span APIs.
  - Optional instrumentation for OpenAI, Anthropic, LiteLLM (non-streaming) that sends full calls to the ingestion API.
- **Install**: `pip install -e .` from `sdk/python`; optional extras: `openai`, `anthropic`, `instrumentation`.

## Data flow

1. **Ingestion**: Clients send events (and optionally traces/spans) with an **X-API-Key** header. The backend resolves the tenant (org/project) from the key and stores data accordingly.
2. **Storage**: Events go to `llm_events`; trace/span data to `traces` and `spans`; optional message/completion content to `llm_messages` and `llm_completions` (subject to project capture policy).
3. **Analytics**: Dashboard and API consume the same data (analytics endpoints, trace list, trace detail).
4. **Admin**: Admin UI uses a separate **X-Admin-Key** to manage organizations, projects, keys, and capture mode.

## Infrastructure

- **Docker Compose**: Runs PostgreSQL, backend, frontend, and nginx. Nginx proxies `/api/` to the backend and `/` to the frontend.
- **Migrations**: Alembic; run `docker compose run --rm backend alembic upgrade head` after first start or after pulling schema changes.
