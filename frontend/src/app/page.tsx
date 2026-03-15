"use client";

import Link from "next/link";
import { useCapabilities } from "@/contexts/CapabilitiesContext";

/**
 * Page d'accueil — style SaaS observability.
 */
export default function HomePage() {
  const { capabilities } = useCapabilities();

  return (
    <>
      <header className="airm-hero">
        <h1 className="airm-hero-title">AI Runtime Monitor</h1>
        <p className="airm-hero-subtitle">
          LLM call observability — traces, metrics and instrumentation.
        </p>
      </header>

      <section className="airm-quick-links">
        <Link href="/dashboard" className="airm-quick-link">
          <span className="airm-quick-link-title">Dashboard</span>
          <span className="airm-quick-link-desc">Résumé, par modèle, provider, série journalière</span>
        </Link>
        <Link href="/dashboard/traces" className="airm-quick-link">
          <span className="airm-quick-link-title">Traces</span>
          <span className="airm-quick-link-desc">Trace list, span and LLM detail, timeline</span>
        </Link>
        {capabilities.features.admin && (
          <Link href="/admin" className="airm-quick-link">
            <span className="airm-quick-link-title">Admin</span>
            <span className="airm-quick-link-desc">Organizations, projects, API keys, capture policy</span>
          </Link>
        )}
      </section>
    </>
  );
}
