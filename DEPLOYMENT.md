# AI Runtime Monitor deployment

Minimal guide to install and run the product on a VPS with Docker Compose. For an overview of deployment options, see [docs/deployment.md](docs/deployment.md).

---

## Prerequisites

- Docker and Docker Compose on the VPS
- Port 80 (or other via `HTTP_PORT`) free for nginx

---

## 1. Installation

```bash
cd /path/to/project
cp .env.example .env
# Edit .env: POSTGRES_PASSWORD required, INGEST_API_KEY recommended in production
```

---

## 2. Environment variables

To be set in `.env` at the project root.

| Variable | Required | Description |
|----------|----------|-------------|
| `POSTGRES_PASSWORD` | Yes | PostgreSQL password |
| `POSTGRES_USER` | No | Default: `airm` |
| `POSTGRES_DB` | No | Default: `airm_lot0` |
| `INGEST_API_KEY` | Recommended in prod | Secret key for POST /events; if set, X-API-Key header is required |
| `CORS_ORIGINS` | No | CORS origins (comma-separated); default: `*`; in prod: e.g. `https://yourdomain.com` |
| `NEXT_PUBLIC_API_BASE_URL` | No | API URL for the frontend; default in prod: `/api` (same origin via nginx) |
| `HTTP_PORT` | No | Nginx listen port; default: `80` |

`DATABASE_URL` is built automatically for the backend from `POSTGRES_*`.

---

## 3. Startup

```bash
docker compose up -d
```

Verification:

```bash
docker compose ps
curl -s http://localhost:80/api/health
# Expected response: {"status":"ok","service":"ai-runtime-monitor","version":"0.1.0"}
```

---

## 4. Alembic migrations

After first startup (postgres ready):

```bash
docker compose run --rm backend alembic upgrade head
```

---

## 5. Reverse proxy (nginx)

Nginx is included in the Compose:

- **Port 80**: exposed on the host (`HTTP_PORT` if needed).
- **`/api/`**: proxy to the backend (FastAPI). E.g. `GET /api/health`, `POST /api/events`, `GET /api/analytics/...`.
- **`/`**: proxy to the frontend (Next.js).

In production, put a domain (DNS) and optionally HTTPS in front of nginx (certbot or similar).

---

## 6. Ingestion key (X-API-Key)

If `INGEST_API_KEY` is set in `.env`:

- **POST /events** requires the **X-API-Key** header with this value.
- Missing or wrong value → 401.

Example (JSON on a single line to avoid shell issues):

```bash
curl -i -X POST http://localhost:80/api/events -H "Content-Type: application/json" -H "X-API-Key: YOUR_SECRET_KEY" -d '{"schema_version":"1.0","timestamp":"2026-03-14T17:00:00Z","org_id":"org_demo","project_id":"project_demo","provider":"openai","model":"gpt-5.4","operation":"chat.completion","status":"success"}'
```

Replace `YOUR_SECRET_KEY` with the value of `INGEST_API_KEY` in your `.env`.  
With `-i` you see HTTP headers and body (e.g. 200 + `{"status":"accepted"}` or 401 if key is missing/wrong).

Python SDK: pass the key to the client:

```python
client = AIRMClient(
    base_url="http://yourdomain.com/api",  # or http://IP/api
    org_id="org_demo",
    project_id="project_demo",
    api_key=os.environ.get("AIRM_API_KEY"),
)
client.send_event(provider="openai", model="gpt-5.4", operation="chat.completion", status="success")
```

---

## 7. SDK test

Backend and nginx running, with key if configured:

```bash
cd sdk/python
export PYTHONPATH=.
# Without key (INGEST_API_KEY empty):
python3 examples/send_events.py

# With key: adapt examples/send_events.py to pass api_key=os.environ.get("INGEST_API_KEY")
# and base_url="http://localhost:80/api" (or the public URL).
```

---

## 8. 30-day retention (purge)

No scheduler in the app. Manual purge or via **system cron** with the provided script.

SQL command (events older than 30 days):

```bash
docker compose exec -T postgres psql -U airm -d airm_lot0 < scripts/purge_retention_30d.sql
```

Shell script (loads `.env`, runs SQL via postgres container):

```bash
chmod +x scripts/purge_retention_30d.sh
./scripts/purge_retention_30d.sh
```

Example cron (every Sunday at 3am):

```cron
0 3 * * 0 cd /path/to/project && ./scripts/purge_retention_30d.sh
```

---

## 9. Restart / stop

```bash
docker compose restart
# or
docker compose down
docker compose up -d
```

---

## 10. Command summary

| Action | Command |
|--------|---------|
| Start | `docker compose up -d` |
| Migrations | `docker compose run --rm backend alembic upgrade head` |
| API health | `curl -s http://localhost:80/api/health` |
| 30-day purge | `./scripts/purge_retention_30d.sh` |
| Stop | `docker compose down` |

Summary: VPS deployment with PostgreSQL, backend, frontend, nginx, optional ingestion key, and documented retention.

For the documentation index and other guides, see [docs/README.md](docs/README.md).
