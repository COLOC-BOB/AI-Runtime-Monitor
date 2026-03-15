# AIRM Python SDK

Minimal Python SDK to send LLM events and traces to **AI Runtime Monitor**. Optional instrumentation for OpenAI, Anthropic, and LiteLLM.

## Installation

```bash
cd sdk/python
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

With instrumentation extras:

```bash
pip install -e ".[openai]"           # OpenAI only
pip install -e ".[anthropic]"        # Anthropic only
pip install -e ".[instrumentation]"  # OpenAI + Anthropic + LiteLLM
```

From PyPI (when published): `pip install airm-sdk`.

## Quick example

Minimal friction: wrap your LLM call in a trace.

```python
from airm_sdk import AIRMClient

client = AIRMClient(
    base_url="http://localhost/api",
    org_id="org_demo",
    project_id="project_demo",
    api_key="airm_...",  # from bootstrap_tenant.py
)

with client.trace("generate_answer"):
    result = llm.generate(prompt)
    print(result)
```

Then open the UI → **Traces** → select **generate_answer**.

Full runnable example: [examples/simple_llm_app](../../examples/simple_llm_app/).

## Configuration

| Parameter   | Description |
|------------|-------------|
| **base_url** | Backend API URL (e.g. `http://localhost/api` or `http://localhost:8000`). |
| **org_id**   | Organization slug (required). |
| **project_id** | Project slug (required). |
| **api_key** | Project API key (required when backend expects X-API-Key). |
| **environment** | Optional (e.g. `dev`, `prod`). |
| **app**     | Optional application name. |

## Tracing

**Context manager** — one trace per block:

```python
with client.trace("my_workflow"):
    # your code
    pass
```

**Manual** — start and end yourself:

```python
trace_id = client.start_trace("My agent", metadata={"env": "dev"})
# ... do work ...
client.end_trace(trace_id)
```

## Spans

Spans are steps inside a trace (e.g. one LLM call, one tool call).

```python
trace_id = client.start_trace("My agent")
span_id = client.start_span(trace_id, "llm_call", "GPT-4 call", metadata={})
# ... perform LLM call, optionally send_event(..., trace_id=trace_id, span_id=span_id) ...
client.end_span(span_id)
client.end_trace(trace_id)
```

Optional: attach messages and completion to a span with `client.log_llm_call(span_id, messages, response, model, ...)` so they appear in the trace detail UI (subject to project capture policy).

## Sending events

For analytics (dashboard by model, provider, status, cost):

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

Required: **provider**, **model**, **operation**, **status** (`success` \| `error` \| `timeout` \| `cancelled`).  
Optional: **trace_id**, **span_id**, **error_type**, **metadata**, etc. On API error the SDK raises `AIRMError`.

## Advanced usage

- **build_event(...)** — build a payload dict without sending (e.g. for batching or custom HTTP).
- **Instrumentation** — capture OpenAI/Anthropic/LiteLLM calls automatically:
  - `instrument_openai(...)` (global) or `wrap_openai(client, ...)` (wrapper).
  - See [docs/sdk.md](../../docs/sdk.md) for `wrap_anthropic`, `wrap_litellm` and full ingest.
- **Capture policy** — what is stored (full / redacted / metrics only) is set per project on the server; the SDK sends data, the backend applies the policy.

## Dependencies

- **Client only**: stdlib (`urllib`, `json`, `datetime`).
- **Instrumentation**: install the relevant extra (`openai`, `anthropic`, or `instrumentation`).

## Reference

- [docs/sdk.md](../../docs/sdk.md) — instrumentation details and examples.
- [docs/CONCEPTS.md](../../docs/CONCEPTS.md) — trace, span, event, project, organization.
