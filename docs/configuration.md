# Configuration

Environment variables are read from a `.env` file at the project root. Copy `.env.example` to `.env` and fill in the values.

## Required

| Variable | Description |
|----------|-------------|
| `POSTGRES_PASSWORD` | PostgreSQL password. Required when using Docker Compose. |

## Database (optional)

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `airm` | PostgreSQL user. |
| `POSTGRES_DB` | `airm_lot0` | PostgreSQL database name. |

`DATABASE_URL` is built automatically for the backend from these variables.

## API and security

| Variable | Required | Description |
|----------|----------|-------------|
| `INGEST_API_KEY` | No (recommended in prod) | Legacy single key for `POST /events`. If set, the X-API-Key header must match. For multi-tenant, use project API keys from the admin instead. |
| `ADMIN_API_KEY` | No (required for admin UI) | Secret for the admin interface. If set, routes under `/admin/*` require the X-Admin-Key header with this value. |

## Frontend and CORS

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_BASE_URL` | `/api` | API base URL used by the frontend. In production behind nginx, `/api` is typical. |
| `CORS_ORIGINS` | `*` | Allowed CORS origins (comma-separated). In production, set to your frontend origin(s). |

## Infrastructure

| Variable | Default | Description |
|----------|---------|-------------|
| `HTTP_PORT` | `80` | Port exposed by nginx on the host. |

## Example `.env`

```bash
POSTGRES_PASSWORD=your_secure_password
POSTGRES_USER=airm
POSTGRES_DB=airm_lot0

# Optional: single-tenant ingestion key (or use project keys from admin)
INGEST_API_KEY=

# Required for admin UI
ADMIN_API_KEY=your_admin_secret

CORS_ORIGINS=*
NEXT_PUBLIC_API_BASE_URL=/api
HTTP_PORT=80
```

Never commit `.env`; it is listed in `.gitignore`.
