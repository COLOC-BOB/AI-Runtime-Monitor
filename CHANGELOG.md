# Changelog

All notable changes to **AI Runtime Monitor** will be documented in this file.

The format is inspired by Keep a Changelog and the project follows semantic versioning where possible.

---

# [0.1.0] - Initial Public Release

## Added

Core platform:

- FastAPI backend for ingestion and trace management
- PostgreSQL storage layer
- Next.js dashboard interface
- Docker Compose deployment

Observability:

- trace and span model
- LLM event ingestion
- timeline visualization of spans
- analytics metrics (tokens, latency, calls)

Ingestion API:

- POST /ingest/llm endpoint
- normalized payload for LLM calls
- automatic trace/span creation
- project API key authentication

SDK (Python):

- OpenAI instrumentation
- Anthropic instrumentation
- LiteLLM instrumentation
- automatic ingestion via wrapper functions

Dashboard:

- traces list
- trace detail view
- execution timeline visualization
- analytics overview
- admin management for organizations and projects

Security:

- API key based project isolation
- admin endpoints protected with ADMIN_API_KEY

Infrastructure:

- Docker Compose stack
- environment configuration via .env
- example configuration in .env.example

Documentation:

- README
- contributing guidelines
- security policy

---

# Upcoming

Planned improvements:

- streaming support for LLM ingestion
- additional SDKs (JavaScript / Node)
- alerting and monitoring
- enhanced analytics
- authentication and RBAC support
