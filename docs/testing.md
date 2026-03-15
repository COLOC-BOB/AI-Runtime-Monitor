# Testing

This page summarizes how to test AI Runtime Monitor. For the full step-by-step procedure and checklist, see [TESTING.md](../TESTING.md) at the repository root.

## Prerequisites

- Backend and PostgreSQL running (`docker compose up -d`).
- Migrations applied: `docker compose run --rm backend alembic upgrade head`.
- If you protect POST /events with a key, set `INGEST_API_KEY` in `.env` (or use a project API key).

## Quick checks

1. **Health**
   ```bash
   curl -s http://localhost:80/api/health
   ```

2. **Inject sample events**
   ```bash
   export AIRM_BASE_URL="http://localhost:80/api"
   export AIRM_API_KEY="<your_project_or_ingest_key>"
   python3 scripts/seed_events.py
   ```
   Expected output: `Summary: … events sent, 0 errors.`

3. **Database**
   ```bash
   docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT COUNT(*) FROM llm_events;"
   ```

4. **Analytics**
   ```bash
   curl -s "http://localhost:80/api/analytics/summary?org_id=org_demo"
   ```

5. **Dashboard**
   - Start frontend: `cd frontend && npm run dev`.
   - Open http://localhost:3000/dashboard, set org_id (e.g. `org_demo`), load, and verify KPIs and tables.

## Reset (optional)

To clear `llm_events` before a new run:

```bash
./scripts/reset_events.sh
```

## Full procedure

See **[TESTING.md](../TESTING.md)** for the complete validation procedure, SQL samples, analytics endpoints, and business checklist.
