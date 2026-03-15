# Testing

How to test AI Runtime Monitor: inject a dataset and validate the full chain (API, analytics, dashboard).

## Prerequisites

- Backend and PostgreSQL running: `docker compose up -d`
- **Migrations up to date** (required; otherwise POST /events may return 500):
  ```bash
  docker compose run --rm backend alembic upgrade head
  ```
- Variable `INGEST_API_KEY` set in `.env` if you protect POST /events (or use a project API key).

## 1. Database reset (optional)

To clear the `llm_events` table before a new injection:

```bash
chmod +x scripts/reset_events.sh
./scripts/reset_events.sh
```

Or manually:

```bash
docker compose exec -T postgres psql -U airm -d airm_lot0 < scripts/reset_events.sql
```

## 2. Dataset injection

The script `scripts/seed_events.py` sends events via the API (SDK):

- **2 org_id**: `org_demo`, `org_acme`
- **2 project_id**: `project_demo`, `project_beta`, `project_acme`
- Several days of timestamps, multiple providers/models, statuses (success, error, timeout, cancelled), varied costs and tokens

Environment variables:

- `AIRM_BASE_URL`: API URL (default: `http://localhost:80/api`)
- `AIRM_API_KEY`: X-API-Key (same value as `INGEST_API_KEY` in `.env` or a project key)

```bash
export AIRM_BASE_URL="http://localhost:80/api"
export AIRM_API_KEY="<your_ingest_or_project_key>"
python3 scripts/seed_events.py
```

Expected output: `Summary: … events sent, 0 errors.`

## 3. Quick checks

**Health**

```bash
curl -s http://localhost:80/api/health
```

**Row count**

```bash
docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT COUNT(*) FROM llm_events;"
```

**Analytics**

```bash
curl -s "http://localhost:80/api/analytics/summary?org_id=org_demo"
curl -s "http://localhost:80/api/analytics/by-model?org_id=org_demo"
curl -s "http://localhost:80/api/analytics/by-status?org_id=org_demo"
curl -s "http://localhost:80/api/analytics/timeseries/daily?org_id=org_demo"
```

**Dashboard**

- Open http://localhost/dashboard (or http://localhost:3000 if frontend dev)
- Set **org_id** (e.g. `org_demo`), click Load
- Verify summary, by model, by provider, by status, daily series

## 4. Command summary

| Action        | Command |
|---------------|---------|
| Reset table   | `./scripts/reset_events.sh` |
| Inject events | `AIRM_API_KEY=<key> python3 scripts/seed_events.py` |
| Count rows    | `docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT COUNT(*) FROM llm_events;"` |
| By-status     | `curl -s "http://localhost:80/api/analytics/by-status?org_id=org_demo"` |

See [docs/README.md](README.md) for the full documentation index.
