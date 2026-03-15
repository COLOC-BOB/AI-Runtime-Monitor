# Example: simple LLM instrumentation

Minimal example that sends one trace to AI Runtime Monitor so you can inspect it in the UI.

## Prerequisites

- AI Runtime Monitor running (e.g. `docker compose up -d`).
- An API key: run `docker compose run --rm backend python scripts/bootstrap_tenant.py org_demo project_demo` and copy the printed key.

## Install dependencies

```bash
pip install -r requirements.txt
```

Or install the SDK from the repo for development:

```bash
pip install -e ../../sdk/python
```

## Run

```bash
export AIRM_API_KEY="airm_..."   # your project key
python app.py
```

Optional: `AIRM_BASE_URL` (default: `http://localhost/api`).

Then open **AI Runtime Monitor** → **Traces** and you should see a trace named `generate_answer`.

## Expected output

```
response to: What is AI Runtime Monitor?
```

In the UI: **Traces** → open the trace **generate_answer** to see the timeline and metadata.

## What it does

- Creates an `AIRMClient` with your API key.
- Uses `client.trace("generate_answer")` to wrap a fake LLM call in a trace.
- The trace is sent to the backend and appears in the Traces list and timeline.

Replace `fake_llm` with your real LLM call (OpenAI, Anthropic, etc.) or use the SDK’s [instrumentation](../../docs/sdk.md) for automatic capture.
