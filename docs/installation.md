# Installation

This guide covers installing and running AI Runtime Monitor locally.

## Requirements

- **Docker** and **Docker Compose**, or
- **Python 3.10+** and **Node.js 18+** for running backend and frontend manually.

## Quick start with Docker

1. **Clone and configure**

   ```bash
   git clone https://github.com/COLOC-BOB/AI-Runtime-Monitor.git
   cd ai-runtime-monitor
   cp .env.example .env
   ```

   Edit `.env` and set at least **POSTGRES_PASSWORD** (required for Docker).

2. **Build and start**

   ```bash
   docker compose build
   docker compose up -d
   ```

3. **Run migrations**

   After the first start (when PostgreSQL is ready):

   ```bash
   docker compose run --rm backend alembic upgrade head
   ```

4. **Open the app**

   - Application: [http://localhost](http://localhost)
   - API health: [http://localhost/api/health](http://localhost/api/health)

## Bootstrap (first tenant and API key)

To create an organization, a project, and an API key (required for sending events):

```bash
docker compose run --rm backend python scripts/bootstrap_tenant.py org_demo project_demo
```

The script prints the **API key once**. Copy it and use it as the **X-API-Key** header when sending events. For more options (e.g. label), see [Ingestion](ingestion.md).

## Next steps

- [Configuration](configuration.md) — environment variables.
- [Ingestion](ingestion.md) — API keys and sending events.
- [Deployment](deployment.md) — production deployment.
