# Python SDK

The AI Runtime Monitor Python SDK lets you send LLM events and manage traces/spans from your application. It also offers optional **instrumentation** for OpenAI, Anthropic, and LiteLLM so that non-streaming calls are automatically sent to the ingestion API.

## Installation

From the repository root:

```bash
cd sdk/python
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

For instrumentation, install extras:

```bash
pip install -e ".[openai]"           # OpenAI only
pip install -e ".[anthropic]"        # Anthropic only
pip install -e ".[instrumentation]"  # OpenAI + Anthropic + LiteLLM
```

## Configuration

Create a client with your API base URL and tenant identifiers:

- **base_url**: Backend API URL (e.g. `http://localhost:8000` or `http://localhost/api`).
- **org_id**: Organization slug (required).
- **project_id**: Project slug (required).
- **api_key**: Project API key (required when the backend expects X-API-Key).
- **environment**, **app**: Optional metadata.

```python
from airm_sdk import AIRMClient

client = AIRMClient(
    base_url="http://localhost/api",
    org_id="org_demo",
    project_id="project_demo",
    api_key="airm_...",
)
```

## Sending events

```python
client.send_event(
    provider="openai",
    model="gpt-4o",
    operation="chat.completion",
    status="success",
    tokens_in=120,
    tokens_out=340,
    duration_ms=850,
    cost_estimated=0.0125,
)
```

Required: **provider**, **model**, **operation**, **status**.  
**status**: `success` | `error` | `timeout` | `cancelled`.  
Optional: **error_type** (`rate_limit`, `auth_error`, `provider_error`, etc.), **trace_id**, **span_id**, **agent**, **task_id**, **metadata**, **timestamp**, and more.

On API error (non-2xx), the SDK raises `AIRMError` (with `status_code`, `body`).

## Traces and spans

**Simple pattern** — wrap a block in a trace:

```python
with client.trace("generate_answer"):
    result = llm.generate(prompt)
```

**Manual control** — start/end trace and spans yourself:

```python
trace_id = client.start_trace("My agent", metadata={"env": "dev"})
span_id = client.start_span(trace_id, "llm_call", "GPT-4 call", metadata={})
# ... perform LLM call ...
client.send_event(..., trace_id=trace_id, span_id=span_id)
client.end_span(span_id)
client.end_trace(trace_id)
```

## Instrumentation (OpenAI example)

To send each non-streaming OpenAI call to AI Runtime Monitor automatically:

```python
from openai import OpenAI
from airm_sdk.instrumentation import wrap_openai

client = OpenAI()
instrumented = wrap_openai(
    client,
    base_url="http://localhost/api",
    api_key="airm_...",
)
resp = instrumented.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello"}],
)
# On success, the call is sent to POST /ingest/llm.
```

Streaming calls (`stream=True`) are not sent. For Anthropic and LiteLLM, use `wrap_anthropic` and `wrap_litellm`; see [sdk/python/README.md](../sdk/python/README.md) for details.

## Capture policy

What is stored (full content, redacted, or metrics only) is determined **per project** on the server (capture_mode). The SDK sends the data; the backend applies the project’s policy. Configure capture mode in the admin UI (project page).

## Full reference

Installation options, `build_event()`, and full parameter lists: [sdk/python/README.md](../sdk/python/README.md).
