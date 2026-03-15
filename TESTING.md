# Testing and validation

Procedure to inject a realistic dataset and validate the full chain (collector, analytics, dashboard). See also [docs/testing.md](docs/testing.md) for a short overview.

---

## 1. Prerequisites

- Backend and PostgreSQL running: `docker compose up -d`
- **Migrations up to date** (required; otherwise POST /events may return 500):
  ```bash
  docker compose run --rm backend alembic upgrade head
  ```
- Variable `INGEST_API_KEY` set in `.env` if you protect POST /events

---

## 2. Database reset (start from scratch)

To clear the `llm_events` table before a new injection:

```bash
cd /path/to/project
chmod +x scripts/reset_events.sh
./scripts/reset_events.sh
```

Or manually:

```bash
docker compose exec -T postgres psql -U airm -d airm_lot0 < scripts/reset_events.sql
```

---

## 3. Dataset injection

The script `scripts/seed_events.py` sends 30 events via the API (SDK):

- **2 org_id**: `org_demo`, `org_acme`
- **2 project_id**: `project_demo`, `project_beta`, `project_acme`
- **Several days**: timestamps over the last 6 days
- **Providers**: openai, anthropic
- **Models**: gpt-4, gpt-4o, gpt-4o-mini, claude-3-opus, claude-3-sonnet, claude-3-haiku
- **Statuses**: success, error, timeout, cancelled
- **error_type** on errors: rate_limit, provider_error, auth_error, timeout, unknown, network_error
- Varied costs, tokens and latencies; some events without agent, task_id or metadata

Environment variables (optional):

- `AIRM_BASE_URL`: API URL (default: `http://localhost:80/api`)
- `AIRM_API_KEY`: X-API-Key (same value as `INGEST_API_KEY` in `.env`)

**Command:**

```bash
cd /path/to/project
export AIRM_BASE_URL="http://localhost:80/api"
export AIRM_API_KEY="<your_ingest_api_key>"
python3 scripts/seed_events.py
```

Expected output: `Summary: 30 events sent, 0 errors.`

---

## 4. Checks

### Row count in database

```bash
docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT COUNT(*) FROM llm_events;"
```

Expected: 30 (or the number of injected events).

### SQL sample

```bash
docker compose exec postgres psql -U airm -d airm_lot0 -c "
SELECT id, org_id, project_id, provider, model, status, error_type, tokens_in, tokens_out, cost_estimated, timestamp::date
FROM llm_events
ORDER BY timestamp DESC
LIMIT 10;
"
```

### All analytics endpoints

```bash
BASE="http://localhost:80/api"
ORG="org_id=org_demo"
curl -s "$BASE/analytics/summary?$ORG"
curl -s "$BASE/analytics/by-model?$ORG"
curl -s "$BASE/analytics/by-provider?$ORG"
curl -s "$BASE/analytics/by-status?$ORG"
curl -s "$BASE/analytics/timeseries/daily?$ORG"
```

Verify responses are JSON with `items` or summary fields, no 404/500 errors.

### Frontend dashboard

1. Start the frontend: `cd frontend && npm run dev`
2. Open http://localhost:3000/dashboard
3. Enter **org_id**: `org_demo` (then Load)
4. Verify: Summary, By model, By provider, **By status**, **Daily series**
5. Test filters: **project_id** = `project_demo`, **from** / **to** over a few days
6. Change **org_id** to `org_acme` and reload

### Statuses and error_type

- **by-status**: at least one row per status (success, error, timeout, cancelled) for org_demo or org_acme
- In database: `SELECT status, error_type, COUNT(*) FROM llm_events GROUP BY 1, 2;` to verify distribution

---

## 5. Business validation checklist

To complete after the checks above:

| Question | Yes / No / Comment |
|----------|---------------------|
| Is the current schema sufficient for our use cases? | |
| Are the normalized statuses (success, error, timeout, cancelled) relevant? | |
| Is the error_type field useful for error analysis? | |
| Are the analytics (summary, by-model, by-provider, by-status, timeseries/daily) readable? | |
| Does the dashboard display the right information? | |
| Do the org_id / project_id / from / to filters behave correctly? | |
| Is the daily series (volume, cost, tokens per day) usable? | |

---

## 6. Command summary

| Action | Command |
|--------|---------|
| Reset table | `./scripts/reset_events.sh` |
| Inject dataset | `AIRM_API_KEY=<your_key> python3 scripts/seed_events.py` |
| Count rows | `docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT COUNT(*) FROM llm_events;"` |
| Sample | `docker compose exec postgres psql -U airm -d airm_lot0 -c "SELECT id, org_id, status, error_type FROM llm_events LIMIT 5;"` |
| Test by-status | `curl -s "http://localhost:80/api/analytics/by-status?org_id=org_demo"` |
| Test timeseries | `curl -s "http://localhost:80/api/analytics/timeseries/daily?org_id=org_demo"` |

---

**Validation ready**: reset, injection, checks and checklist are in place to validate the full chain.

For the documentation index and a short testing overview, see [docs/testing.md](docs/testing.md) and [docs/README.md](docs/README.md).
