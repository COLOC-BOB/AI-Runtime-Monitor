"use client";

/**
 * Trace detail (lot9) + LLM Calls (lot10) + Timeline (lot15).
 */
import { useParams } from "next/navigation";
import { useEffect, useCallback, useState } from "react";
import { PageHeader, BackLink, SectionCard, StatusBadge } from "@/components/ui";
import { TraceTimeline } from "@/components/timeline";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const TRACES_KEY = "airm_traces_api_key";

type LLMMessage = {
  role: string;
  content: string;
  tool_name?: string | null;
  tool_arguments?: Record<string, unknown> | null;
  created_at: string;
};

type LLMCompletion = {
  model: string;
  response: string;
  prompt_tokens?: number | null;
  completion_tokens?: number | null;
  total_tokens?: number | null;
  finish_reason?: string | null;
  created_at: string;
};

type Span = {
  span_id: string;
  trace_id: string;
  parent_span_id: string | null;
  type: string;
  name: string;
  status: string;
  started_at: string;
  ended_at: string | null;
  duration_ms: number | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
  llm?: { messages: LLMMessage[]; completion: LLMCompletion | null };
};

type Trace = {
  trace_id: string;
  org_id: string;
  project_id: string;
  name: string;
  status: string;
  started_at: string;
  ended_at: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
};

type Detail = {
  trace: Trace;
  spans: Span[];
};

function contentDisplay(content: string): string {
  if (content === "[NOT_STORED]") return "(aucun contenu stocké — politique du projet)";
  return content || "(vide)";
}

export default function TraceDetailPage() {
  const params = useParams();
  const traceId = params?.traceId as string;
  const [data, setData] = useState<Detail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!traceId) return;
    const apiKey = typeof window !== "undefined" ? window.sessionStorage.getItem(TRACES_KEY) : null;
    if (!apiKey) {
      setError("API key not found. Go back to the trace list and enter the key.");
      setLoading(false);
      return;
    }
    let cancelled = false;
    fetch(`${API_BASE}/traces/${traceId}`, { headers: { "X-API-Key": apiKey } })
      .then((res) => {
        if (!res.ok) throw new Error(res.status === 404 ? "Trace introuvable." : `HTTP ${res.status}`);
        return res.json();
      })
      .then((d) => {
        if (!cancelled) setData(d);
      })
      .catch((e) => {
        if (!cancelled) setError(e instanceof Error ? e.message : "Error");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [traceId]);

  const handleSpanClick = useCallback((spanId: string) => {
    const el = document.getElementById(`span-${spanId}`);
    if (el) {
      window.location.hash = `span-${spanId}`;
      el.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, []);

  if (loading) {
    return (
      <>
        <PageHeader title="Trace detail" />
        <div className="airm-message airm-message-loading">Loading…</div>
      </>
    );
  }
  if (error) {
    return (
      <>
        <PageHeader title="Trace detail">
          <BackLink href="/dashboard/traces">← Trace list</BackLink>
        </PageHeader>
        <div className="airm-message airm-message-error">{error}</div>
      </>
    );
  }
  if (!data) return null;

  const { trace, spans } = data;
  return (
    <>
      <PageHeader title={trace.name}>
        <BackLink href="/dashboard/traces">← Trace list</BackLink>
      </PageHeader>

      <p className="airm-page-meta">
        {trace.trace_id} · <StatusBadge status={trace.status} /> · started {new Date(trace.started_at).toLocaleString()}
        {trace.ended_at && ` · ended ${new Date(trace.ended_at).toLocaleString()}`}
      </p>

      {spans.length > 0 && (
        <SectionCard title="Timeline (order and duration)">
          <TraceTimeline trace={trace} spans={spans} onSpanClick={handleSpanClick} />
        </SectionCard>
      )}

      <SectionCard title={`Spans (${spans.length})`}>
        {spans.length > 0 ? (
          <div className="airm-table-wrap">
          <table className="airm-table">
            <thead>
              <tr>
                <th>type</th>
                <th>name</th>
                <th>status</th>
                <th>started_at</th>
                <th>duration_ms</th>
              </tr>
            </thead>
            <tbody>
              {spans.map((s) => (
                <tr key={s.span_id} id={`span-${s.span_id}`}>
                  <td>{s.type}</td>
                  <td>{s.name}</td>
                  <td><StatusBadge status={s.status} /></td>
                  <td>{new Date(s.started_at).toLocaleString()}</td>
                  <td>{s.duration_ms ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        ) : (
          <p className="airm-empty">Aucun span.</p>
        )}
      </SectionCard>

      {spans.some((s) => s.llm && (s.llm.messages?.length > 0 || s.llm.completion)) && (
        <SectionCard title="LLM Calls (lot10)">
          {spans.filter((s) => s.llm && (s.llm.messages?.length > 0 || s.llm.completion)).map((s) => (
            <div key={s.span_id} className="airm-card" style={{ marginBottom: "var(--space-md)" }}>
              <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "var(--space-sm)" }}>
                Span: {s.name} ({s.type}) · <span className="airm-cell-mono">{s.span_id}</span>
                {s.llm?.completion && (
                  <> · model: {s.llm.completion.model}
                    {s.llm.completion.prompt_tokens != null && ` · tokens: ${s.llm.completion.prompt_tokens} in / ${s.llm.completion.completion_tokens ?? ""} out`}
                  </>
                )}
              </div>
              <div style={{ fontSize: "0.9rem" }}>
                {s.llm?.messages?.map((m, i) => (
                  <div key={i} style={{ marginBottom: "var(--space-sm)" }}>
                    <strong style={{ textTransform: "uppercase", fontSize: "0.75rem" }}>{m.role}</strong>
                    <div className="airm-content-block">{contentDisplay(m.content)}</div>
                  </div>
                ))}
                {s.llm?.completion && (
                  <div style={{ marginTop: "var(--space-sm)" }}>
                    <strong style={{ textTransform: "uppercase", fontSize: "0.75rem" }}>ASSISTANT</strong>
                    <div className="airm-content-block airm-content-block-assistant">
                      {contentDisplay(s.llm.completion.response)}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </SectionCard>
      )}
    </>
  );
}
