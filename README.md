# AI Runtime Monitor 🛡️

[![CI](https://github.com/COLOC-BOB/ai-runtime-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/COLOC-BOB/ai-runtime-monitor/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

AI Runtime Monitor is a lightweight, self-hosted observability and privacy layer for LLM applications. It allows you to trace, monitor, and control your AI executions with a focus on data privacy and operational visibility.

## 🚀 Features

- **End-to-end Tracing**: Capture the full lifecycle of LLM requests (traces and spans).
- **Privacy Control**: Integrated `capture_mode` to automatically redact sensitive content or focus only on metrics.
- **Unified Admin Workspace**: Manage organizations, projects, and API keys through a powerful centralized interface.
- **Analytics Dashboard**: Real-time visibility into token usage, model performance, and costs.
- **Universal Ingestion**: Flexible API for ingesting traces from any Python or JavaScript environment.
- **Native Python SDK**: Effortless instrumentation for existing AI workflows.

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python), SQLAlchemy, PostgreSQL.
- **Frontend**: Next.js 14, React, Vanilla CSS.
- **Observability**: Custom spans/traces schema optimized for LLM logic.
- **Infrastructure**: Docker & Docker Compose ready.

## 🏁 Quick Start

### 1. Requirements
- Docker & Docker Compose
- Or Python 3.10+ & Node.js 18+ for manual setupt

### 2. Setup with Docker
```bash
git clone https://github.com/<org>/ai-runtime-monitor.git
cd ai-runtime-monitor
cp .env.example .env
# Edit .env: set at least POSTGRES_PASSWORD (required for Docker).

docker compose build
docker compose up -d
```
The application will be available at [http://localhost](http://localhost).

### 3. Setup with Python SDK
```python
from airm_sdk import AIRMSDK

sdk = AIRMSDK(api_key="your_project_key", base_url="http://localhost/api")

with sdk.start_trace(name="My AI Workflow"):
    # Your LLM logic here
    pass
```

## 📖 Documentation

- [Documentation index](docs/README.md)
- [Architecture](docs/architecture.md)
- [Installation](docs/installation.md)
- [Configuration](docs/configuration.md)
- [Ingestion](docs/ingestion.md)
- [Traces](docs/traces.md)
- [Python SDK](docs/sdk.md) · [SDK reference](sdk/python/README.md)

## 🤝 Contributing

We welcome contributions! Please see our [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to get started.

## 🛡️ Security

For security vulnerability reports, please refer to [SECURITY.md](SECURITY.md).

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
