# Traces and spans

AI Runtime Monitor supports **traces** (full executions, e.g. a conversation or agent run) and **spans** (steps within a trace). LLM events can be linked to a trace and span via `trace_id` and `span_id`.

## Model

- **Trace**: one execution — id, trace_id, org_id, project_id, name, status, started_at, ended_at, metadata.
- **Span**: one step in a trace — id, span_id, trace_id, parent_span_id (optional), type, name, status, started_at, ended_at, metadata.

Common span types: `llm_call`, `tool_call`, `chain_step`, `user_input`, `output`.

## API (X-API-Key required)

All trace/span endpoints require a **project API key** (X-API-Key). org_id and project_id are derived from the key.

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/traces` | Start a trace (body: name, optional metadata). Returns trace_id. |
| POST | `/traces/{trace_id}/spans` | Create a span (body: type, name, optional parent_span_id, metadata). Returns span_id. |
| POST | `/spans/{span_id}/end` | End a span. |
| POST | `/traces/{trace_id}/end` | End a trace. |
| GET | `/traces` | List traces (query: limit, offset, from, to). |
| GET | `/traces/{trace_id}` | Trace detail with spans (chronological). |

## Linking events to traces

When sending an event (**POST /events**), you can include `trace_id` and `span_id` in the payload to attach the LLM call to a trace/span. The Python SDK’s `send_event()` accepts optional `trace_id` and `span_id` parameters.

## Universal LLM ingestion

**POST /ingest/llm** accepts a single JSON payload with `trace`, `span`, and `llm` blocks. The backend creates or reuses the trace and span and stores messages, completion, and an llm_event in one call. This is the same API used by the SDK instrumentation (OpenAI, Anthropic, LiteLLM). See the backend API or SDK docs for the full schema.

## Dashboard

- **/dashboard/traces**: List traces (enter your project API key, then load).
- **/dashboard/traces/[traceId]**: Trace detail with timeline, spans table, and LLM call content (when stored).

## Timeline

The trace detail page shows a **timeline**: spans as horizontal blocks ordered by time and hierarchy (parent_span_id). Block width is duration; indentation is depth. Clicking a block scrolls to the corresponding row in the spans table.
