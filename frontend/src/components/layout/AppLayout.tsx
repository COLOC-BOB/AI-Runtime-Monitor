"use client";

import Sidebar from "./Sidebar";
import Topbar from "./Topbar";

/**
 * Layout SaaS : Sidebar fixe + Topbar sticky + zone contenu.
 */
export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="airm-app">
      <Sidebar />
      <div className="airm-main-wrap">
        <Topbar />
        <main className="airm-main">
          <div className="airm-main-narrow">{children}</div>
        </main>
      </div>
    </div>
  );
}
