"use client";

/**
 * Admin (lot12) - Organization detail: info + project list + create project.
 */
import Link from "next/link";
import { useRouter, useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { BackLink, SectionCard, EmptyState } from "@/components/ui";
import { adminFetch, getAdminKey } from "../../lib";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

type Project = { id: number; slug: string; capture_mode: string; created_at: string };

export default function AdminOrgDetailPage() {
  const router = useRouter();
  const params = useParams();
  const orgSlug = params?.orgSlug as string;
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [createSlug, setCreateSlug] = useState("");
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!getAdminKey() || !orgSlug) return;
    setLoading(true);
    setError(null);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(orgSlug)}/projects`);
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (res.status === 404) {
        setError("Organisation introuvable.");
        setLoading(false);
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setProjects(Array.isArray(data) ? data : []);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    } finally {
      setLoading(false);
    }
  }, [router, orgSlug]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!createSlug.trim() || !orgSlug) return;
    setCreateError(null);
    setSuccess(null);
    setCreateLoading(true);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(orgSlug)}/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: createSlug.trim() }),
      });
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      const text = await res.text();
      if (!res.ok) throw new Error(text || `HTTP ${res.status}`);
      setSuccess("Projet créé.");
      setCreateSlug("");
      load();
    } catch (e) {
      setCreateError(e instanceof Error ? e.message : "Error");
    } finally {
      setCreateLoading(false);
    }
  };

  if (!orgSlug) return null;

  return (
    <>
      <div className="airm-mb-lg">
        <BackLink href="/admin/organizations">← Organisations</BackLink>
        {" · "}
        <BackLink href="/admin">Admin</BackLink>
      </div>

      <SectionCard title="Create a project">
        <form className="airm-form-row" onSubmit={handleCreate}>
          <div className="airm-field">
            <label htmlFor="slug">Project slug</label>
            <input
              id="slug"
              className="airm-input"
              value={createSlug}
              onChange={(e) => setCreateSlug(e.target.value)}
              placeholder="mon_projet"
            />
          </div>
          <button type="submit" className="airm-btn airm-btn-primary" disabled={createLoading}>
            {createLoading ? "Creating…" : "Create"}
          </button>
        </form>
        {createError && <div className="airm-message airm-message-error">{createError}</div>}
        {success && <div className="airm-message airm-message-success">{success}</div>}
      </SectionCard>

      <SectionCard title="Projets">
        {loading && <div className="airm-message airm-message-loading">Loading…</div>}
        {error && <div className="airm-message airm-message-error">{error}</div>}
        {!loading && !error && projects.length === 0 && <EmptyState message="No projects." />}
        {!loading && !error && projects.length > 0 && (
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {projects.map((p) => (
              <li key={p.id} style={{ padding: "var(--space-sm) 0", borderBottom: "1px solid var(--color-border)" }}>
                <Link href={`/admin/organizations/${encodeURIComponent(orgSlug)}/projects/${encodeURIComponent(p.slug)}`} style={{ color: "var(--color-primary)", fontWeight: 500, textDecoration: "none" }}>
                  {p.slug}
                </Link>
                <span style={{ color: "var(--color-text-muted)", fontSize: "0.85rem", marginLeft: "var(--space-sm)" }}>
                  — {p.capture_mode} · created {new Date(p.created_at).toLocaleDateString()}
                </span>
              </li>
            ))}
          </ul>
        )}
      </SectionCard>
    </>
  );
}
