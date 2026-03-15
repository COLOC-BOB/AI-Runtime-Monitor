"use client";

/**
 * Admin (lot12) - Project detail: capture_mode + API keys (list, create, revoke).
 */
import Link from "next/link";
import { useRouter, useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { BackLink, SectionCard, EmptyState } from "@/components/ui";
import { adminFetch, getAdminKey, CAPTURE_MODE_LABELS } from "../../../../lib";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const CAPTURE_MODES = ["metrics_only", "redacted_content", "full_content"] as const;

type ProjectDetail = { id: number; slug: string; organization_slug: string; capture_mode: string; created_at: string };
type ApiKeyItem = { id: number; label: string | null; key_prefix: string; created_at: string };
type ApiKeyCreated = { id: number; key: string; key_prefix: string; label: string | null; created_at: string };

export default function AdminProjectDetailPage() {
  const router = useRouter();
  const params = useParams();
  const orgSlug = params?.orgSlug as string;
  const projectSlug = params?.projectSlug as string;
  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [keys, setKeys] = useState<ApiKeyItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [captureMode, setCaptureMode] = useState("");
  const [captureSaving, setCaptureSaving] = useState(false);
  const [captureSuccess, setCaptureSuccess] = useState<string | null>(null);
  const [newKeyLabel, setNewKeyLabel] = useState("");
  const [keyCreating, setKeyCreating] = useState(false);
  const [newKeyResult, setNewKeyResult] = useState<ApiKeyCreated | null>(null);
  const [keyError, setKeyError] = useState<string | null>(null);
  const [revokingId, setRevokingId] = useState<number | null>(null);

  const enc = (s: string) => encodeURIComponent(s);

  const loadProject = useCallback(async () => {
    if (!getAdminKey() || !orgSlug || !projectSlug) return;
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${enc(orgSlug)}/projects/${enc(projectSlug)}`);
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (res.status === 404) {
        setError("Project not found.");
        setLoading(false);
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setProject(data);
      setCaptureMode(data.capture_mode || "full_content");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    }
  }, [router, orgSlug, projectSlug]);

  const loadKeys = useCallback(async () => {
    if (!getAdminKey() || !orgSlug || !projectSlug) return;
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${enc(orgSlug)}/projects/${enc(projectSlug)}/api-keys`);
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setKeys(Array.isArray(data) ? data : []);
    } catch {
      // ignore
    }
  }, [orgSlug, projectSlug]);

  useEffect(() => {
    if (!getAdminKey()) {
      router.push("/admin");
      return;
    }
    let done = false;
    (async () => {
      await loadProject();
      if (!done) await loadKeys();
      if (!done) setLoading(false);
    })();
    return () => { done = true; };
  }, [loadProject, loadKeys, router]);

  const handleSaveCaptureMode = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!CAPTURE_MODES.includes(captureMode as typeof CAPTURE_MODES[number])) return;
    setCaptureSaving(true);
    setCaptureSuccess(null);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${enc(orgSlug)}/projects/${enc(projectSlug)}/privacy`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ capture_mode: captureMode }),
      });
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      setCaptureSuccess("Policy updated.");
      loadProject();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    } finally {
      setCaptureSaving(false);
    }
  };

  const handleCreateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    setKeyError(null);
    setNewKeyResult(null);
    setKeyCreating(true);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${enc(orgSlug)}/projects/${enc(projectSlug)}/api-keys`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ label: newKeyLabel.trim() || null }),
      });
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Error");
      setNewKeyResult(data);
      setNewKeyLabel("");
      loadKeys();
    } catch (e) {
      setKeyError(e instanceof Error ? e.message : "Error");
    } finally {
      setKeyCreating(false);
    }
  };

  const handleRevoke = async (keyId: number) => {
    if (!confirm("Revoke this key? It can no longer be used.")) return;
    setRevokingId(keyId);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${enc(orgSlug)}/projects/${enc(projectSlug)}/api-keys/${keyId}`, {
        method: "DELETE",
      });
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      setNewKeyResult(null);
      loadKeys();
    } catch (e) {
      setKeyError(e instanceof Error ? e.message : "Error");
    } finally {
      setRevokingId(null);
    }
  };

  const copyKey = (raw: string) => {
    navigator.clipboard.writeText(raw);
    // could add a brief "Copied" feedback
  };

  if (!orgSlug || !projectSlug) return null;

  return (
    <>
      <div className="airm-mb-lg">
        <BackLink href={`/admin/organizations/${enc(orgSlug)}`}>← {orgSlug}</BackLink>
        {" · "}
        <BackLink href="/admin/organizations">Organisations</BackLink>
      </div>

      {loading && <div className="airm-message airm-message-loading">Loading…</div>}
      {error && <div className="airm-message airm-message-error">{error}</div>}

      {project && !loading && (
        <>
          <SectionCard title="Capture policy">
            <p style={{ fontSize: "0.9rem", color: "var(--color-text-muted)", marginBottom: "var(--space-md)" }}>
              Defines what is stored for this project&apos;s LLM calls (messages, responses). See <code style={{ background: "var(--color-bg)", padding: "2px 6px", borderRadius: "var(--radius-sm)" }}>PRIVACY_LOT11</code>.
            </p>
            <form onSubmit={handleSaveCaptureMode} style={{ marginBottom: "var(--space-md)" }}>
              <div style={{ marginBottom: "var(--space-md)" }}>
                {CAPTURE_MODES.map((mode) => (
                  <label key={mode} style={{ display: "block", marginBottom: "var(--space-sm)" }}>
                    <input type="radio" name="capture_mode" value={mode} checked={captureMode === mode} onChange={() => setCaptureMode(mode)} style={{ marginRight: "var(--space-sm)" }} />
                    <strong>{mode}</strong>
                    <span style={{ display: "block", fontSize: "0.85rem", color: "var(--color-text-muted)", marginLeft: "1.5rem" }}>
                      {CAPTURE_MODE_LABELS[mode] ?? mode}
                    </span>
                  </label>
                ))}
              </div>
              <button type="submit" className="airm-btn airm-btn-primary" disabled={captureSaving}>
                {captureSaving ? "Saving…" : "Save"}
              </button>
            </form>
            {captureSuccess && <div className="airm-message airm-message-success">{captureSuccess}</div>}
          </SectionCard>

          <SectionCard title="API keys">
            <p style={{ fontSize: "0.9rem", color: "var(--color-text-muted)", marginBottom: "var(--space-md)" }}>
              Keys allow sending events and traces for this project (X-API-Key). The raw key is shown only at creation time.
            </p>

            {newKeyResult && (
              <div className="airm-message airm-message-success" style={{ marginBottom: "var(--space-md)" }}>
                <p style={{ fontWeight: 600, marginTop: 0 }}>Key created — copy it now, it will not be shown again.</p>
                <div style={{ display: "flex", alignItems: "center", gap: "var(--space-sm)", flexWrap: "wrap" }}>
                  <code style={{ flex: "1", minWidth: 200, padding: "var(--space-sm)", background: "var(--color-surface)", borderRadius: "var(--radius-sm)", wordBreak: "break-all" }}>
                    {newKeyResult.key}
                  </code>
                  <button type="button" className="airm-btn airm-btn-primary" onClick={() => copyKey(newKeyResult.key)}>
                    Copy
                  </button>
                </div>
                <p style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: 0 }}>Prefix: {newKeyResult.key_prefix} · Created {new Date(newKeyResult.created_at).toLocaleString()}</p>
              </div>
            )}

            <form className="airm-form-row" onSubmit={handleCreateKey} style={{ marginBottom: "var(--space-md)" }}>
              <div className="airm-field">
                <label htmlFor="key_label">Label (optional)</label>
                <input id="key_label" className="airm-input" value={newKeyLabel} onChange={(e) => setNewKeyLabel(e.target.value)} placeholder="e.g. prod" />
              </div>
              <button type="submit" className="airm-btn airm-btn-primary" disabled={keyCreating}>
                {keyCreating ? "Creating…" : "Generate key"}
              </button>
            </form>
            {keyError && <div className="airm-message airm-message-error">{keyError}</div>}

            <h3 style={{ fontSize: "1rem", marginBottom: "var(--space-sm)" }}>Existing keys</h3>
            {keys.length === 0 && <EmptyState message="No keys." />}
            {keys.length > 0 && (
              <table className="airm-table">
                <thead>
                  <tr>
                    <th>Label</th>
                    <th>Prefix</th>
                    <th>Created</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {keys.map((k) => (
                    <tr key={k.id}>
                      <td>{k.label ?? "—"}</td>
                      <td className="airm-cell-mono">{k.key_prefix}</td>
                      <td>{new Date(k.created_at).toLocaleString()}</td>
                      <td>
                        <button type="button" className="airm-btn airm-btn-danger" style={{ padding: "var(--space-xs) var(--space-sm)", fontSize: "0.85rem" }} onClick={() => handleRevoke(k.id)} disabled={revokingId === k.id}>
                          {revokingId === k.id ? "…" : "Revoke"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </SectionCard>
        </>
      )}
    </>
  );
}
