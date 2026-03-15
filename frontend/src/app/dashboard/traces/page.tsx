"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import {
  SectionCard,
  StatusBadge,
  EmptyState,
} from "@/components/ui";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const TRACES_KEY = "airm_traces_api_key";

type TraceItem = {
  trace_id: string;
  name: string;
  status: string;
  started_at: string;
  ended_at: string | null;
  span_count: number;
};

export default function TracesListPage() {
  const [apiKey, setApiKey] = useState("");
  const [items, setItems] = useState<TraceItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (keyToUse?: string) => {
    const activeKey = keyToUse || apiKey;
    if (!activeKey || !activeKey.trim()) return;
    
    setError(null);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/traces?limit=50`, {
        headers: { "X-API-Key": activeKey.trim() },
      });
      if (!res.ok) {
        const t = await res.text();
        throw new Error(t || `HTTP ${res.status}`);
      }
      const data = await res.json();
      setItems(data.items ?? []);
      setTotal(data.total ?? 0);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error loading traces.");
    } finally {
      setLoading(false);
    }
  }, [apiKey]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const stored = window.sessionStorage.getItem(TRACES_KEY);
    if (stored) {
      setApiKey(stored);
      load(stored);
    }
  }, [load]);

  useEffect(() => {
    const refresh = () => {
      const stored = window.sessionStorage.getItem(TRACES_KEY);
      setApiKey(stored || "");
      if (stored) load(stored);
      else {
        setItems([]);
        setTotal(0);
      }
    };
    window.addEventListener("airm-keys-updated", refresh);
    return () => window.removeEventListener("airm-keys-updated", refresh);
  }, [load]);

  return (
    <>
      <SectionCard 
        title="Traces" 
        description="List of instrumented LLM executions."
      >
        {!apiKey ? (
          <div className="airm-flex airm-flex-center airm-p-lg" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
            <EmptyState 
              message="API key required" 
              description="Enter a project key to view traces."
            />
            <button 
              className="airm-btn airm-btn-primary"
              style={{ marginTop: 'var(--space-md)' }}
              onClick={() => window.dispatchEvent(new CustomEvent("airm-open-key-modal", { detail: "project" }))}
            >
              Enter project key
            </button>
          </div>
        ) : (
          <div className="airm-flex airm-flex-between airm-mb-md" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--space-md)' }}>
            <div>
              <StatusBadge status="active" /> 
              <span style={{ marginLeft: 'var(--space-sm)', fontSize: '0.875rem' }}>Connected with project key</span>
            </div>
            <button 
              className="airm-btn airm-btn-ghost airm-btn-xs"
              onClick={() => load(apiKey)}
              disabled={loading}
            >
              {loading ? "Actualisation..." : "Actualiser"}
            </button>
          </div>
        )}
      </SectionCard>

      {error && <div className="airm-message airm-message-error">{error}</div>}
      {loading && items.length === 0 && (
        <div className="airm-message airm-message-loading">Loading…</div>
      )}

      {items.length > 0 && (
        <SectionCard title={`Traces (${total})`}>
          <div className="airm-table-wrap">
          <table className="airm-table">
            <thead>
              <tr>
                <th>trace_id</th>
                <th>name</th>
                <th>status</th>
                <th>started_at</th>
                <th>spans</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map((row) => (
                <tr key={row.trace_id}>
                  <td className="airm-cell-mono">{row.trace_id}</td>
                  <td>{row.name}</td>
                  <td><StatusBadge status={row.status} /></td>
                  <td>{row.started_at ? new Date(row.started_at).toLocaleString() : "—"}</td>
                  <td>{row.span_count}</td>
                  <td>
                    <Link href={`/dashboard/traces/${row.trace_id}`} className="airm-btn airm-btn-ghost" style={{ padding: "var(--space-xs) var(--space-sm)", fontSize: "0.875rem" }}>
                      Detail
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        </SectionCard>
      )}

      {!loading && items.length === 0 && !error && apiKey && (
        <EmptyState message="No traces. Send traces via the SDK (start_trace, start_span, end_span, end_trace)." />
      )}
    </>
  );
}
