# Core concepts

Short definitions for the main concepts in AI Runtime Monitor. Useful before reading [Architecture](architecture.md), [Traces](traces.md), or [Ingestion](ingestion.md).

## Trace

A **trace** is one execution of a workflow: for example one agent run, one conversation, or one “generate answer” call. It has:

- A unique **trace_id**
- **name** (e.g. `generate_answer`, `My agent`)
- **status** (e.g. running, completed)
- **started_at** / **ended_at**
- Optional **metadata**

Traces group all the steps (spans) of that execution so you can inspect the full flow in the UI timeline.

## Span

A **span** is one step inside a trace: an LLM call, a tool call, a chain step, etc. It has:

- A unique **span_id**
- **trace_id** (parent trace)
- Optional **parent_span_id** (for nested steps)
- **type** (e.g. `llm_call`, `tool_call`, `chain_step`)
- **name**, **status**, **started_at**, **ended_at**
- Optional **metadata**

Spans can have **LLM data** attached (messages + completion) when you use the trace/span API or the ingest endpoint. What is stored (full content, redacted, or metrics only) depends on the project’s **capture policy**.

## Event

An **event** is one LLM usage record sent to **POST /events**: model, provider, tokens, duration, status, cost, etc. Events are the raw data for the **analytics dashboard** (by model, provider, status, timeseries).

Events can optionally be **linked to a trace and span** via `trace_id` and `span_id` so that analytics and trace views stay consistent.

## Project

A **project** is the scope for your data: events, traces, and spans belong to a project. Each project has:

- A **slug** (e.g. `project_demo`)
- **API keys** (used in `X-API-Key` to send data)
- A **capture policy** (what is stored for prompts/responses: full, redacted, or metrics only)

You create projects (and keys) via the **admin UI** or the bootstrap script.

## Organization

An **organization** is the top-level tenant. It groups **projects**. Each project belongs to one organization (e.g. `org_demo`). Org and project slugs are resolved from the **API key** when you send events or traces; you don’t send them in the payload in multi-tenant mode (anti-impersonation).

---

**See also:** [Traces and spans](traces.md) (API and model), [Ingestion](ingestion.md) (API keys and sending data).
