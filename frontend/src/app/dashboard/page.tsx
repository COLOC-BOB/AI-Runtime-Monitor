"use client";

/**
 * Dashboard analytics (lot3) — LLM metrics visualization.
 */
import { useCallback, useState } from "react";
import {
  StatCard,
  SectionCard,
  EmptyState,
} from "@/components/ui";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

type Summary = {
  total_events: number;
  total_tokens_in: number;
  total_tokens_out: number;
  total_cost_estimated: string;
  avg_duration_ms: number | null;
  success_count: number;
  error_count: number;
};

type ByModelRow = {
  model: string;
  total_events: number;
  total_tokens_in: number;
  total_tokens_out: number;
  total_cost_estimated: string;
  avg_duration_ms: number | null;
};

type ByProviderRow = {
  provider: string;
  total_events: number;
  total_tokens_in: number;
  total_tokens_out: number;
  total_cost_estimated: string;
  avg_duration_ms: number | null;
};

type ByStatusRow = {
  status: string;
  total_events: number;
  total_tokens_in: number;
  total_tokens_out: number;
  total_cost_estimated: string;
  avg_duration_ms: number | null;
};

type DailyRow = {
  date: string;
  total_events: number;
  total_cost_estimated: string;
  total_tokens_in: number;
  total_tokens_out: number;
};

type DashboardData = {
  summary: Summary | null;
  byModel: ByModelRow[];
  byProvider: ByProviderRow[];
  byStatus: ByStatusRow[];
  daily: DailyRow[];
};

function toISOIfNeeded(v: string): string {
  if (!v.trim()) return "";
  const s = v.trim();
  if (s.endsWith("Z") || s.includes("+") || s.match(/\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/)) return s;
  return s.length <= 16 ? `${s}:00.000Z` : s;
}

function buildParams(orgId: string, projectId: string, from: string, to: string): string {
  const p = new URLSearchParams();
  p.set("org_id", orgId);
  if (projectId.trim()) p.set("project_id", projectId.trim());
  const fromIso = toISOIfNeeded(from);
  const toIso = toISOIfNeeded(to);
  if (fromIso) p.set("from", fromIso);
  if (toIso) p.set("to", toIso);
  return p.toString();
}

/** Coût affiché avec au plus 4 décimales. */
function formatCost(value: string | number | null | undefined): string {
  if (value == null || value === "") return "—";
  const n = typeof value === "string" ? parseFloat(value) : value;
  if (Number.isNaN(n)) return String(value);
  return n.toFixed(4).replace(/\.?0+$/, "") || "0";
}

/** Durée en ms : entier ou 1 décimale. */
function formatDuration(value: number | null | undefined): string {
  if (value == null) return "—";
  const n = Number(value);
  if (Number.isNaN(n)) return "—";
  return n % 1 === 0 ? n.toFixed(0) : n.toFixed(1);
}

export default function DashboardPage() {
  const [orgId, setOrgId] = useState("org_demo");
  const [projectId, setProjectId] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<DashboardData | null>(null);

  const load = useCallback(async () => {
    if (!orgId.trim()) {
      setError("org_id est obligatoire.");
      return;
    }
    setError(null);
    setLoading(true);
    setData(null);
    const q = buildParams(orgId, projectId, from, to);
    try {
      const [summaryRes, byModelRes, byProviderRes, byStatusRes, dailyRes] = await Promise.all([
        fetch(`${API_BASE}/analytics/summary?${q}`),
        fetch(`${API_BASE}/analytics/by-model?${q}`),
        fetch(`${API_BASE}/analytics/by-provider?${q}`),
        fetch(`${API_BASE}/analytics/by-status?${q}`),
        fetch(`${API_BASE}/analytics/timeseries/daily?${q}`),
      ]);
      if (!summaryRes.ok || !byModelRes.ok || !byProviderRes.ok || !byStatusRes.ok || !dailyRes.ok) {
        const t = await summaryRes.text();
        throw new Error(t || `HTTP ${summaryRes.status}`);
      }
      const [summary, byModelJson, byProviderJson, byStatusJson, dailyJson] = await Promise.all([
        summaryRes.json(),
        byModelRes.json(),
        byProviderRes.json(),
        byStatusRes.json(),
        dailyRes.json(),
      ]);
      setData({
        summary,
        byModel: byModelJson.items ?? [],
        byProvider: byProviderJson.items ?? [],
        byStatus: byStatusJson.items ?? [],
        daily: dailyJson.items ?? [],
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error loading data.");
    } finally {
      setLoading(false);
    }
  }, [orgId, projectId, from, to]);

  return (
    <>
      <SectionCard title="Filters" description="Filter by organization, project and period.">
        <form
          className="airm-form-row"
          onSubmit={(e) => {
            e.preventDefault();
            load();
          }}
        >
          <div className="airm-field">
            <label htmlFor="org_id">org_id *</label>
            <input
              id="org_id"
              className="airm-input"
              value={orgId}
              onChange={(e) => setOrgId(e.target.value)}
              placeholder="org_demo"
            />
          </div>
          <div className="airm-field">
            <label htmlFor="project_id">project_id</label>
            <input
              id="project_id"
              className="airm-input"
              value={projectId}
              onChange={(e) => setProjectId(e.target.value)}
              placeholder="optionnel"
            />
          </div>
          <div className="airm-field">
            <label htmlFor="from">from</label>
            <input
              id="from"
              className="airm-input"
              type="datetime-local"
              value={from}
              onChange={(e) => setFrom(e.target.value)}
            />
          </div>
          <div className="airm-field">
            <label htmlFor="to">to</label>
            <input
              id="to"
              className="airm-input"
              type="datetime-local"
              value={to}
              onChange={(e) => setTo(e.target.value)}
            />
          </div>
          <button type="submit" className="airm-btn airm-btn-primary" disabled={loading}>
            {loading ? "Loading…" : "Load"}
          </button>
        </form>
      </SectionCard>

      {error && <div className="airm-message airm-message-error">{error}</div>}
      {loading && !data && (
        <div className="airm-message airm-message-loading">Loading analytics…</div>
      )}

      {data && !loading && (
        <>
          <SectionCard title="Summary">
            {data.summary ? (
              <div className="airm-stats">
                <StatCard label="total_events" value={data.summary.total_events} />
                <StatCard label="total_tokens_in" value={data.summary.total_tokens_in} />
                <StatCard label="total_tokens_out" value={data.summary.total_tokens_out} />
                <StatCard label="total_cost_estimated" value={formatCost(data.summary.total_cost_estimated)} />
                <StatCard label="avg_duration_ms" value={formatDuration(data.summary.avg_duration_ms)} />
                <StatCard label="success_count" value={data.summary.success_count} />
                <StatCard label="error_count" value={data.summary.error_count} />
              </div>
            ) : (
              <EmptyState message="No data." />
            )}
          </SectionCard>

          <SectionCard title="By model">
            {data.byModel.length > 0 ? (
              <div className="airm-table-wrap">
              <table className="airm-table">
                <thead>
                  <tr>
                    <th>model</th>
                    <th>total_events</th>
                    <th>total_tokens_in</th>
                    <th>total_tokens_out</th>
                    <th>total_cost_estimated</th>
                    <th>avg_duration_ms</th>
                  </tr>
                </thead>
                <tbody>
                  {data.byModel.map((row) => (
                    <tr key={row.model}>
                      <td>{row.model}</td>
                      <td>{row.total_events}</td>
                      <td>{row.total_tokens_in}</td>
                      <td>{row.total_tokens_out}</td>
                      <td>{formatCost(row.total_cost_estimated)}</td>
                      <td>{formatDuration(row.avg_duration_ms)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
            ) : (
              <EmptyState message="No data by model." />
            )}
          </SectionCard>

          <SectionCard title="Par provider">
            {data.byProvider.length > 0 ? (
              <div className="airm-table-wrap">
              <table className="airm-table">
                <thead>
                  <tr>
                    <th>provider</th>
                    <th>total_events</th>
                    <th>total_tokens_in</th>
                    <th>total_tokens_out</th>
                    <th>total_cost_estimated</th>
                    <th>avg_duration_ms</th>
                  </tr>
                </thead>
                <tbody>
                  {data.byProvider.map((row) => (
                    <tr key={row.provider}>
                      <td>{row.provider}</td>
                      <td>{row.total_events}</td>
                      <td>{row.total_tokens_in}</td>
                      <td>{row.total_tokens_out}</td>
                      <td>{formatCost(row.total_cost_estimated)}</td>
                      <td>{formatDuration(row.avg_duration_ms)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
            ) : (
              <EmptyState message="No data by provider." />
            )}
          </SectionCard>

          <SectionCard title="Par status">
            {data.byStatus.length > 0 ? (
              <div className="airm-table-wrap">
              <table className="airm-table">
                <thead>
                  <tr>
                    <th>status</th>
                    <th>total_events</th>
                    <th>total_tokens_in</th>
                    <th>total_tokens_out</th>
                    <th>total_cost_estimated</th>
                    <th>avg_duration_ms</th>
                  </tr>
                </thead>
                <tbody>
                  {data.byStatus.map((row) => (
                    <tr key={row.status}>
                      <td>{row.status}</td>
                      <td>{row.total_events}</td>
                      <td>{row.total_tokens_in}</td>
                      <td>{row.total_tokens_out}</td>
                      <td>{formatCost(row.total_cost_estimated)}</td>
                      <td>{formatDuration(row.avg_duration_ms)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
            ) : (
              <EmptyState message="No data by status." />
            )}
          </SectionCard>

          <SectionCard title="Daily series">
            {data.daily.length > 0 ? (
              <div className="airm-table-wrap">
              <table className="airm-table">
                <thead>
                  <tr>
                    <th>date</th>
                    <th>total_events</th>
                    <th>total_cost_estimated</th>
                    <th>total_tokens_in</th>
                    <th>total_tokens_out</th>
                  </tr>
                </thead>
                <tbody>
                  {data.daily.map((row) => (
                    <tr key={row.date}>
                      <td>{row.date}</td>
                      <td>{row.total_events}</td>
                      <td>{formatCost(row.total_cost_estimated)}</td>
                      <td>{row.total_tokens_in}</td>
                      <td>{row.total_tokens_out}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
            ) : (
              <EmptyState message="No daily data." />
            )}
          </SectionCard>
        </>
      )}

      {!data && !loading && !error && (
        <EmptyState message="Renseignez org_id et cliquez sur « Charger » pour afficher les analytics." />
      )}
    </>
  );
}
