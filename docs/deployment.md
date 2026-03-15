# Deployment

This guide covers deploying AI Runtime Monitor on a VPS with Docker Compose.

## Prerequisites

- Docker and Docker Compose on the server.
- Port 80 (or another port via `HTTP_PORT`) free for nginx.

## 1. Installation

```bash
cd /path/to/project
cp .env.example .env
# Edit .env: set POSTGRES_PASSWORD (required), INGEST_API_KEY recommended in production.
```

## 2. Environment variables

See [Configuration](configuration.md) for the full list. Key variables:

- **POSTGRES_PASSWORD** (required)
- **INGEST_API_KEY** (recommended in production; or use project keys from admin)
- **ADMIN_API_KEY** (required for admin UI)
- **CORS_ORIGINS** (e.g. `https://yourdomain.com` in production)
- **NEXT_PUBLIC_API_BASE_URL** (default `/api` when served behind nginx)

## 3. Start services

```bash
docker compose up -d
```

Verify:

```bash
docker compose ps
curl -s http://localhost:80/api/health
# Expected: {"status":"ok","service":"ai-runtime-monitor","version":"0.1.0"}
```

## 4. Migrations

After the first start:

```bash
docker compose run --rm backend alembic upgrade head
```

## 5. Nginx

The Compose stack includes nginx:

- **Port 80** is exposed on the host (or use `HTTP_PORT`).
- **/api/** is proxied to the backend (FastAPI).
- **/** is proxied to the frontend (Next.js).

In production, configure a domain (DNS) and HTTPS (e.g. certbot) in front of nginx.

## 6. Ingestion key

If **INGEST_API_KEY** is set, **POST /events** requires the **X-API-Key** header with that value. For multi-tenant, create project keys in the admin UI and use those in the X-API-Key header.

Example (replace with your key):

```bash
curl -i -X POST http://localhost:80/api/events \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_SECRET_KEY" \
  -d '{"schema_version":"1.0","timestamp":"2026-03-14T17:00:00Z","org_id":"org_demo","project_id":"project_demo","provider":"openai","model":"gpt-4o","operation":"chat.completion","status":"success"}'
```

## 7. 30-day retention (purge)

The app does not run a built-in scheduler. Use manual purge or a system cron job:

```bash
chmod +x scripts/purge_retention_30d.sh
./scripts/purge_retention_30d.sh
```

Example cron (e.g. every Sunday at 3:00):

```cron
0 3 * * 0 cd /path/to/project && ./scripts/purge_retention_30d.sh
```

## 8. Restart / stop

```bash
docker compose restart
# or
docker compose down
docker compose up -d
```

## Command summary

| Action | Command |
|--------|---------|
| Start | `docker compose up -d` |
| Migrations | `docker compose run --rm backend alembic upgrade head` |
| API health | `curl -s http://localhost:80/api/health` |
| 30-day purge | `./scripts/purge_retention_30d.sh` |
| Stop | `docker compose down` |

See [Configuration](configuration.md) and [docs/README.md](README.md) for related guides.
