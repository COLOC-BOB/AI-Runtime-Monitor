# AIRM Python SDK

Minimal Python SDK to send LLM events to **AI Runtime Monitor** (endpoint `POST /events`). Supports traces/spans and optional instrumentation for OpenAI, Anthropic, and LiteLLM.

## Installation

### With a virtual environment (recommended on Linux/Debian)

On Ubuntu/Debian 12+, Python may require installing packages inside a venv. Create a venv then install:

**Option 1 — SDK + OpenAI in one command (recommended for instrumentation):**

```bash
cd sdk/python
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[openai]"
```

**Option 2 — SDK only, then openai separately:**

```bash
cd sdk/python
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install openai
```

For Anthropic: `pip install -e ".[anthropic]"`. For all (OpenAI + Anthropic + LiteLLM): `pip install -e ".[instrumentation]"`.

If venv creation fails, install first: `sudo apt install python3.12-venv`, then remove a partial `.venv` if needed (`rm -rf .venv`) and retry.

To run the instrumentation example:

```bash
export AIRM_BASE_URL="http://localhost:80/api"
export AIRM_ORG_ID="org_demo"
export AIRM_PROJECT_ID="project_demo"
export AIRM_API_KEY="your_project_key"
export OPENAI_API_KEY="your_openai_key"
export PYTHONPATH=.
python examples/instrument_openai_demo.py
```

To leave the venv: `deactivate`.

### Without venv (if your system allows)

```bash
cd ai-runtime-monitor/sdk/python
pip3 install -e .
```

To run examples without installing:

```bash
cd sdk/python
export PYTHONPATH=.
python3 examples/send_events.py
```

## Configuration

Create a client with the API URL and tenant identifiers:

- **base_url**: Backend URL (e.g. `http://localhost:8000`)
- **org_id**: Organization slug (required)
- **project_id**: Project slug (required)
- **environment**: Optional (e.g. `dev`, `prod`)
- **app**: Optional (application name)
- **api_key**: Optional; required when the backend expects X-API-Key (e.g. project key or INGEST_API_KEY)

## Usage

```python
from airm_sdk import AIRMClient
from airm_sdk.client import AIRMError

client = AIRMClient(
    base_url="http://localhost:8000",
    org_id="org_demo",
    project_id="project_demo",
    environment="dev",
    app="demo-app",
    api_key="your_key",  # required when backend requires X-API-Key
)

# Send an event
client.send_event(
    provider="openai",
    model="gpt-4o",
    operation="chat.completion",
    tokens_in=120,
    tokens_out=340,
    duration_ms=850,
    status="success",
    cost_estimated=0.0125,
    agent="assistant-demo",
    task_id="task_001",
    metadata={"feature": "my-feature"},
)
```

Required parameters for `send_event()`: **provider**, **model**, **operation**, **status**.  
**status**: normalized values `success` | `error` | `timeout` | `cancelled`.  
**error_type** (optional): `rate_limit` | `auth_error` | `provider_error` | `network_error` | `timeout` | `unknown`.  
Other optional fields: tokens_in, tokens_out, duration_ms, cost_estimated, agent, task_id, error_code, metadata, timestamp.

On API error (non-2xx), the SDK raises `AIRMError` (optional attributes: `status_code`, `body`).

## Build payload without sending

To get a dictionary compatible with `POST /events` without a network call:

```python
payload = client.build_event(
    provider="openai",
    model="gpt-4o",
    operation="chat.completion",
    status="success",
    tokens_in=100,
    tokens_out=200,
)
# Manual send or other use
```

## Full example

See `examples/send_events.py`: client creation, sending a success event and an error event.

## Automatic instrumentation

To capture **OpenAI** calls automatically without calling `send_event()` manually:

1. Call once at startup:

```python
from airm_sdk import instrument_openai

instrument_openai(
    base_url="http://localhost:80/api",
    org_id="org_demo",
    project_id="project_demo",
    environment="dev",
    app="demo-app",
    api_key="your_key",  # required when backend requires X-API-Key
    agent="my-agent",    # optional
    default_metadata={"env": "dev"},  # optional
)
```

2. Use the OpenAI SDK as usual; each `client.chat.completions.create(...)` will send an event to AIRM.

**Captured automatically**: provider=`openai`, model, operation=`chat.completion`, status (success/error/timeout), tokens_in/tokens_out when available, duration_ms, error_type on error (simple classification).

**Current limits**: only **OpenAI** is supported (chat.completions.create); no streaming; no Anthropic, LangChain or LiteLLM in this legacy helper. If sending to AIRM fails, the LLM call is unchanged and the original exception is never swallowed.

**Example**: `examples/instrument_openai_demo.py`.

For **wrap_openai**, **wrap_anthropic**, and **wrap_litellm** (recommended for full ingest), see the main docs: [docs/sdk.md](../../docs/sdk.md).

## Dependencies

- **Client only**: stdlib only (`urllib`, `json`, `datetime`).
- **OpenAI instrumentation**: the `openai` package must be installed (`pip install openai`). Not a required dependency of the SDK so the client can be used without OpenAI.

## Capture policy

When using `log_llm_call()` or instrumentation that sends messages and responses to the backend, **what is actually stored** (full content, redacted, or metrics only) is defined **on the server**, per project. The SDK sends the data; the backend applies the project mode (`metrics_only`, `redacted_content`, `full_content`). Configure capture mode in the admin UI (project page) or see [docs/ingestion.md](../../docs/ingestion.md) and [docs/architecture.md](../../docs/architecture.md).
