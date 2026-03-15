"use client";

/**
 * Admin (lot12) - Organization list + create.
 */
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { BackLink, SectionCard, EmptyState } from "@/components/ui";
import { adminFetch, getAdminKey, clearAdminKey } from "../lib";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

type Organization = { id: number; slug: string; created_at: string };

export default function AdminOrganizationsPage() {
  const router = useRouter();
  const [list, setList] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [createSlug, setCreateSlug] = useState("");
  const [createLoading, setCreateLoading] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!getAdminKey()) {
      router.push("/admin");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await adminFetch(API_BASE, "/admin/organizations");
      if (res.status === 401 || res.status === 503) {
        router.push("/admin");
        return;
      }
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setList(Array.isArray(data) ? data : []);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    } finally {
      setLoading(false);
    }
  }, [router]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!createSlug.trim()) return;
    setCreateError(null);
    setSuccess(null);
    setCreateLoading(true);
    try {
      const res = await adminFetch(API_BASE, "/admin/organizations", {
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
      setSuccess("Organization created.");
      setCreateSlug("");
      load();
    } catch (e) {
      setCreateError(e instanceof Error ? e.message : "Error");
    } finally {
      setCreateLoading(false);
    }
  };

  if (!getAdminKey() && !loading) return null;

  return (
    <>
      <div className="airm-mb-lg">
        <BackLink href="/admin">← Admin</BackLink>
        {" · "}
        <button type="button" className="airm-btn airm-btn-ghost" style={{ padding: 0, fontSize: "inherit" }} onClick={() => { clearAdminKey(); router.push("/admin"); }}>
          Log out admin
        </button>
      </div>

      <SectionCard title="Create an organization">
        <form className="airm-form-row" onSubmit={handleCreate}>
          <div className="airm-field">
            <label htmlFor="slug">Slug</label>
            <input
              id="slug"
              className="airm-input"
              value={createSlug}
              onChange={(e) => setCreateSlug(e.target.value)}
              placeholder="mon_org"
            />
          </div>
          <button type="submit" className="airm-btn airm-btn-primary" disabled={createLoading}>
            {createLoading ? "Creating…" : "Create"}
          </button>
        </form>
        {createError && <div className="airm-message airm-message-error">{createError}</div>}
        {success && <div className="airm-message airm-message-success">{success}</div>}
      </SectionCard>

      <SectionCard title="List">
        {loading && <div className="airm-message airm-message-loading">Chargement…</div>}
        {error && <div className="airm-message airm-message-error">{error}</div>}
        {!loading && !error && list.length === 0 && <EmptyState message="No organizations." />}
        {!loading && !error && list.length > 0 && (
          <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {list.map((o) => (
              <li key={o.id} style={{ padding: "var(--space-sm) 0", borderBottom: "1px solid var(--color-border)" }}>
                <Link href={`/admin/organizations/${encodeURIComponent(o.slug)}`} style={{ color: "var(--color-primary)", fontWeight: 500, textDecoration: "none" }}>
                  {o.slug}
                </Link>
                <span style={{ color: "var(--color-text-muted)", fontSize: "0.85rem", marginLeft: "var(--space-sm)" }}>
                  — created {new Date(o.created_at).toLocaleDateString()}
                </span>
              </li>
            ))}
          </ul>
        )}
      </SectionCard>
    </>
  );
}
