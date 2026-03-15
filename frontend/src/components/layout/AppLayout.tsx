"use client";

import Sidebar from "./Sidebar";
import Topbar from "./Topbar";
import { useCapabilities } from "@/contexts/CapabilitiesContext";

/**
 * Layout SaaS : Sidebar fixe + Topbar sticky + zone contenu + footer édition.
 */
export default function AppLayout({ children }: { children: React.ReactNode }) {
  const { capabilities, loading } = useCapabilities();

  return (
    <div className="airm-app">
      <Sidebar />
      <div className="airm-main-wrap">
        <Topbar />
        <main className="airm-main">
          <div className="airm-main-narrow">{children}</div>
        </main>
        {!loading && (
          <footer className="airm-footer">
            <span className="airm-footer-edition">
              {capabilities.edition === "enterprise"
                ? "Enterprise Edition"
                : "Community Edition"}
            </span>
          </footer>
        )}
      </div>
    </div>
  );
}
