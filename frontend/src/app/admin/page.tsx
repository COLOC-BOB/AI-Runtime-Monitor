"use client";

import { useEffect, useState, useCallback } from "react";
import { 
  SectionCard, 
  EmptyState, 
  StatusBadge
} from "@/components/ui";
import { getAdminKey, adminFetch, CAPTURE_MODE_LABELS } from "./lib";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const CAPTURE_MODES = ["metrics_only", "redacted_content", "full_content"] as const;

type Organization = { id: number; slug: string; created_at: string };
type Project = { id: number; slug: string; capture_mode: string; created_at: string };
type ApiKeyItem = { id: number; label: string | null; key_prefix: string; created_at: string };
type ApiKeyCreated = { id: number; key: string; key_prefix: string; label: string | null; created_at: string };

export default function AdminWorkspacePage() {
  const [isAdminAuth, setIsAdminAuth] = useState(false);
  const [loading, setLoading] = useState(true);
  
  // Selection State
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [selectedOrg, setSelectedOrg] = useState<string | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProject, setSelectedProject] = useState<string | null>(null);
  const [projectDetail, setProjectDetail] = useState<Project | null>(null);
  const [apiKeys, setApiKeys] = useState<ApiKeyItem[]>([]);
  
  // Operation State
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState(false);
  const [newOrgSlug, setNewOrgSlug] = useState("");
  const [newProjectSlug, setNewProjectSlug] = useState("");
  const [newKeyLabel, setNewKeyLabel] = useState("");
  const [createdKey, setCreatedKey] = useState<ApiKeyCreated | null>(null);
  const [captureMode, setCaptureMode] = useState<string>("full_content");

  const checkAuth = useCallback(() => {
    const hasKey = !!getAdminKey();
    setIsAdminAuth(hasKey);
    return hasKey;
  }, []);

  const fetchOrgs = useCallback(async () => {
    try {
      const res = await adminFetch(API_BASE, "/admin/organizations");
      if (res.ok) setOrganizations(await res.json());
      else if (res.status === 401) checkAuth();
    } catch (e) { setError("Error loading organizations"); }
  }, [checkAuth]);

  const fetchProjects = useCallback(async (orgSlug: string) => {
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(orgSlug)}/projects`);
      if (res.ok) setProjects(await res.json());
    } catch (e) { setError("Error loading projects"); }
  }, []);

  const fetchProjectDetail = useCallback(async (orgSlug: string, projectSlug: string) => {
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(orgSlug)}/projects/${encodeURIComponent(projectSlug)}`);
      if (res.ok) {
        const data = await res.json();
        setProjectDetail(data);
        setCaptureMode(data.capture_mode);
      }
      
      const keysRes = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(orgSlug)}/projects/${encodeURIComponent(projectSlug)}/api-keys`);
      if (keysRes.ok) setApiKeys(await keysRes.json());
    } catch (e) { setError("Error loading detail"); }
  }, []);

  useEffect(() => {
    if (checkAuth()) fetchOrgs();
    setLoading(false);
    window.addEventListener("airm-keys-updated", checkAuth);
    return () => window.removeEventListener("airm-keys-updated", checkAuth);
  }, [checkAuth, fetchOrgs]);

  useEffect(() => {
    if (selectedOrg) {
      fetchProjects(selectedOrg);
      setSelectedProject(null);
      setProjectDetail(null);
    }
  }, [selectedOrg, fetchProjects]);

  useEffect(() => {
    if (selectedOrg && selectedProject) {
      fetchProjectDetail(selectedOrg, selectedProject);
    }
  }, [selectedOrg, selectedProject, fetchProjectDetail]);

  const handleCreateOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newOrgSlug.trim()) return;
    setActionLoading(true);
    try {
      const res = await adminFetch(API_BASE, "/admin/organizations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: newOrgSlug.trim() }),
      });
      if (res.ok) {
        setNewOrgSlug("");
        fetchOrgs();
      }
    } finally { setActionLoading(false); }
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newProjectSlug.trim() || !selectedOrg) return;
    setActionLoading(true);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(selectedOrg)}/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: newProjectSlug.trim() }),
      });
      if (res.ok) {
        setNewProjectSlug("");
        fetchProjects(selectedOrg);
      }
    } finally { setActionLoading(false); }
  };

  const handleUpdatePrivacy = async (mode: string) => {
    if (!selectedOrg || !selectedProject) return;
    setActionLoading(true);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(selectedOrg)}/projects/${encodeURIComponent(selectedProject)}/privacy`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ capture_mode: mode }),
      });
      if (res.ok) {
        setCaptureMode(mode);
        fetchProjectDetail(selectedOrg, selectedProject);
      }
    } finally { setActionLoading(false); }
  };

  const handleGenerateKey = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedOrg || !selectedProject) return;
    setActionLoading(true);
    try {
      const res = await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(selectedOrg)}/projects/${encodeURIComponent(selectedProject)}/api-keys`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ label: newKeyLabel.trim() || null }),
      });
      if (res.ok) {
        setCreatedKey(await res.json());
        setNewKeyLabel("");
        fetchProjectDetail(selectedOrg, selectedProject);
      }
    } finally { setActionLoading(false); }
  };

  const handleRevokeKey = async (id: number) => {
    if (!confirm("Revoke this key?") || !selectedOrg || !selectedProject) return;
    try {
      await adminFetch(API_BASE, `/admin/organizations/${encodeURIComponent(selectedOrg)}/projects/${encodeURIComponent(selectedProject)}/api-keys/${id}`, {
        method: "DELETE"
      });
      fetchProjectDetail(selectedOrg, selectedProject);
    } catch {}
  };

  if (loading) return <div className="airm-message airm-message-loading">Loading...</div>;

  if (!isAdminAuth) {
    return (
      <div className="airm-narrow" style={{ margin: "100px auto" }}>
        <SectionCard title="Administration" description="Access to this area requires an admin key.">
          <button 
            className="airm-btn airm-btn-primary airm-btn-full"
            onClick={() => window.dispatchEvent(new CustomEvent("airm-open-key-modal", { detail: "admin" }))}
          >
            Enter Admin Key
          </button>
        </SectionCard>
      </div>
    );
  }

  return (
    <div className="airm-admin-workspace">
      {/* Column 1: Organizations */}
      <div className="airm-admin-col airm-admin-col-nav">
        <div className="airm-admin-col-header">
          <h3>Organisations</h3>
        </div>
        <div className="airm-admin-col-content">
          <form onSubmit={handleCreateOrg} className="airm-mb-md">
            <input 
              className="airm-input airm-input-full airm-mb-xs" 
              placeholder="Nouveau slug..." 
              value={newOrgSlug}
              onChange={(e) => setNewOrgSlug(e.target.value)}
            />
            <button className="airm-btn airm-btn-ghost airm-btn-full airm-btn-xs" disabled={actionLoading}>+ Ajouter</button>
          </form>
          <div className="airm-admin-list">
            {organizations.map(org => (
              <button 
                key={org.slug} 
                className={`airm-admin-list-item ${selectedOrg === org.slug ? "active" : ""}`}
                onClick={() => setSelectedOrg(org.slug)}
              >
                {org.slug}
              </button>
            ))}
            {organizations.length === 0 && <span className="airm-text-muted">Aucune org.</span>}
          </div>
        </div>
      </div>

      {/* Column 2: Projects */}
      <div className="airm-admin-col airm-admin-col-nav">
        <div className="airm-admin-col-header">
          <h3>Projets {selectedOrg && `(${selectedOrg})`}</h3>
        </div>
        <div className="airm-admin-col-content">
          {!selectedOrg ? (
            <EmptyState message="Select an organization" />
          ) : (
            <>
              <form onSubmit={handleCreateProject} className="airm-mb-md">
                <input 
                  className="airm-input airm-input-full airm-mb-xs" 
                  placeholder="New project..." 
                  value={newProjectSlug}
                  onChange={(e) => setNewProjectSlug(e.target.value)}
                />
                <button className="airm-btn airm-btn-ghost airm-btn-full airm-btn-xs" disabled={actionLoading}>+ Create</button>
              </form>
              <div className="airm-admin-list">
                {projects.map(p => (
                  <button 
                    key={p.slug} 
                    className={`airm-admin-list-item ${selectedProject === p.slug ? "active" : ""}`}
                    onClick={() => setSelectedProject(p.slug)}
                  >
                    <span className="airm-admin-list-item-title">{p.slug}</span>
                    <span className="airm-admin-list-item-meta">{p.capture_mode}</span>
                  </button>
                ))}
                {projects.length === 0 && <span className="airm-text-muted">No project.</span>}
              </div>
            </>
          )}
        </div>
      </div>

      {/* Column 3: Details */}
      <div className="airm-admin-col airm-admin-col-detail">
        <div className="airm-admin-col-header">
          <h3>Project details</h3>
        </div>
        <div className="airm-admin-col-content">
          {!selectedProject ? (
            <EmptyState message="Select a project to see details" />
          ) : (
            <div className="airm-admin-detail-view">
              <section className="airm-mb-lg">
                <h4>Politique de Capture</h4>
                <div className="airm-capture-grid">
                  {CAPTURE_MODES.map(mode => (
                    <button 
                      key={mode}
                      className={`airm-capture-option ${captureMode === mode ? "active" : ""}`}
                      onClick={() => handleUpdatePrivacy(mode)}
                    >
                      <strong>{mode}</strong>
                      <p>{CAPTURE_MODE_LABELS[mode]}</p>
                    </button>
                  ))}
                </div>
              </section>

              <section>
                <h4>API keys</h4>
                {createdKey && (
                  <div className="airm-message airm-message-success airm-mb-md">
                    <strong>Key generated (copy now):</strong>
                    <div className="airm-flex airm-mt-xs" style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-sm)' }}>
                      <code className="airm-code" style={{ flex: 1 }}>{createdKey.key}</code>
                      <button className="airm-btn airm-btn-xs" onClick={() => {
                        navigator.clipboard.writeText(createdKey.key);
                        alert("Copied!");
                      }}>Copier</button>
                    </div>
                  </div>
                )}
                <form onSubmit={handleGenerateKey} className="airm-form-row airm-mb-md">
                  <input 
                    className="airm-input" 
                    placeholder="Label (ex: prod)" 
                    value={newKeyLabel}
                    onChange={(e) => setNewKeyLabel(e.target.value)}
                  />
                  <button className="airm-btn airm-btn-primary" disabled={actionLoading}>Generate</button>
                </form>

                <table className="airm-table">
                  <thead>
                    <tr>
                      <th>Label</th>
                      <th>Prefix</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {apiKeys.map(k => (
                      <tr key={k.id}>
                        <td>{k.label || "—"}</td>
                        <td className="airm-cell-mono">{k.key_prefix}</td>
                        <td>
                          <button className="airm-btn airm-btn-danger airm-btn-xs" onClick={() => handleRevokeKey(k.id)}>Revoke</button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </section>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
