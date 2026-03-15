# Contributing to AI Runtime Monitor

Thank you for considering contributing to **AI Runtime Monitor**.

This document explains how to set up a development environment and how to contribute safely to the project.

---

# Project Architecture

The repository is organized into three main components.

backend/
FastAPI application responsible for:
- ingestion API
- trace management
- analytics queries
- admin management

frontend/
Next.js dashboard responsible for:
- traces visualization
- timeline UI
- analytics interface
- admin management

sdk/python/
Python SDK responsible for:
- LLM instrumentation
- automatic ingestion
- provider wrappers

---

# Development Environment

## Requirements

- Docker
- Docker Compose
- Python 3.10+
- Node.js 18+

---

# Running the Project

Clone the repository:

```bash
git clone https://github.com/COLOC-BOB/ai-runtime-monitor.git
cd ai-runtime-monitor
```

Create environment configuration:

```bash
cp .env.example .env
# Edit .env (at least POSTGRES_PASSWORD for Docker).
```

Build and start the full stack:

```bash
docker compose build
docker compose up -d
```

Services started:

- backend API
- frontend dashboard
- PostgreSQL database

Dashboard:

http://localhost

---

# Backend Development

Backend uses **FastAPI**.

Location:

backend/app/

Structure:

api/
HTTP routes

services/
business logic

schemas/
pydantic models

models/
database models

Typical command for local backend development:

```bash
cd backend
uvicorn app.main:app --reload
```

---

# Frontend Development

Frontend uses **Next.js**.

Location:

frontend/

Run development server:

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

---

# SDK Development

Python SDK located in:

sdk/python/airm_sdk/

The SDK is intentionally lightweight and avoids heavy dependencies.

Testing SDK locally:

```bash
cd sdk/python
pip install -e .
# Then run examples (see sdk/python/README.md).
```

---

# Code Style

Backend:

- Python
- FastAPI conventions
- service-layer architecture
- type hints required

Frontend:

- TypeScript
- React functional components
- Tailwind / CSS tokens
- modular components

SDK:

- minimal dependencies
- simple and stable APIs

---

# Pull Request Guidelines

Before submitting a PR:

1. Ensure the code builds and runs locally
2. Avoid breaking API compatibility
3. Add comments when logic is complex
4. Keep changes focused and small

Recommended workflow:

fork → feature branch → pull request

Example branch name:

feature/timeline-improvement

---

# Reporting Issues

When reporting an issue include:

- description
- reproduction steps
- expected behavior
- actual behavior
- environment (OS / Docker / Python version)

---

# Security

If you discover a security issue, do **not** open a public issue.

Follow the process described in:

SECURITY.md

---

# Code of Conduct

Contributors are expected to:

- be respectful
- provide constructive feedback
- keep discussions technical and productive

---

# License

By contributing, you agree that your contributions will be licensed under the project's license.
