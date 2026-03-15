"use client";

import Link from "next/link";
import { useCapabilities } from "@/contexts/CapabilitiesContext";

/**
 * Admin route protection: when admin is not available (community edition),
 * show a clear message instead of 404-style broken UI.
 */
export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { capabilities, loading } = useCapabilities();

  if (loading) {
    return (
      <div className="airm-main-narrow" style={{ padding: "var(--space-xl)", textAlign: "center" }}>
        <p className="airm-text-muted">Chargement…</p>
      </div>
    );
  }

  if (!capabilities.features.admin) {
    return (
      <div className="airm-main-narrow" style={{ padding: "var(--space-xl)", textAlign: "center", maxWidth: "32rem", margin: "0 auto" }}>
        <h2 style={{ fontSize: "1.25rem", marginBottom: "var(--space-md)" }}>
          Non disponible en édition Community
        </h2>
        <p className="airm-text-muted" style={{ marginBottom: "var(--space-lg)" }}>
          L’administration (organisations, projets, clés API) est réservée à l’édition Enterprise.
        </p>
        <Link href="/" className="airm-btn airm-btn-primary">
          Retour à l’accueil
        </Link>
      </div>
    );
  }

  return <>{children}</>;
}
