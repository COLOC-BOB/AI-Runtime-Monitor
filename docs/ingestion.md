# Ingestion

AI Runtime Monitor accepts LLM events and traces via HTTP APIs. Access is controlled by **API keys** (per project) or, optionally, a single legacy key.

## Multi-tenant API keys

- Each **project** can have one or more API keys. Keys are created in the **admin UI** or via the bootstrap script.
- **POST /events** and trace/span endpoints require the **X-API-Key** header.
- The backend **resolves the tenant** (org_id, project_id) from the key. Values in the payload for org_id/project_id are ignored (anti-impersonation).
- Keys are stored as **SHA-256 hashes**; the plain key is shown only once at creation.

## Legacy single key (optional)

If you set **INGEST_API_KEY** in `.env`, the backend also accepts that value in the X-API-Key header and uses **org_id** and **project_id** from the request body. Use this only for transition or single-tenant setups.

## Bootstrap script (first key)

From the project root, with the backend and database running:

```bash
docker compose run --rm backend python scripts/bootstrap_tenant.py org_demo project_demo
```

Optional label for the key:

```bash
docker compose run --rm backend python scripts/bootstrap_tenant.py org_demo project_demo --label "Dev key"
```

Copy the printed key and use it in the **X-API-Key** header.

## Sending events

Example with curl:

```bash
curl -s -X POST http://localhost:80/api/events \
  -H "Content-Type: application/json" \
  -H "X-API-Key: airm_XXXXXXXXXXXX..." \
  -d '{
    "schema_version": "1.0",
    "timestamp": "2026-03-14T17:00:00Z",
    "org_id": "ignored",
    "project_id": "ignored",
    "provider": "openai",
    "model": "gpt-4",
    "operation": "chat.completion",
    "status": "success",
    "tokens_in": 10,
    "tokens_out": 20
  }'
```

The event is stored with the org_id and project_id tied to the key. For full options (traces, universal LLM ingest), see [Traces](traces.md) and the API reference.

## After schema changes

If you have just applied migrations that add or change API key tables, restart the backend so it uses the new code:

```bash
docker compose run --rm backend alembic upgrade head
docker compose up -d --force-recreate backend
```
