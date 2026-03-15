"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import { KeyModal } from "@/components/ui";
import { getAdminKey } from "@/app/admin/lib";
import { useCapabilities } from "@/contexts/CapabilitiesContext";

const TRACES_KEY = "airm_traces_api_key";

function useTheme() {
  const [theme, setTheme] = useState<"light" | "dark">("light");

  useEffect(() => {
    const stored = typeof window !== "undefined" ? (localStorage.getItem("airm-theme") as "light" | "dark" | null) : null;
    const prefersDark = typeof window !== "undefined" && window.matchMedia("(prefers-color-scheme: dark)").matches;
    const initial = stored ?? (prefersDark ? "dark" : "light");
    setTheme(initial);
    document.documentElement.setAttribute("data-theme", initial);
  }, []);

  const toggle = () => {
    const next = theme === "light" ? "dark" : "light";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("airm-theme", next);
  };

  return { theme, toggle };
}

function pageTitleFromPath(pathname: string): string {
  if (pathname === "/") return "Accueil";
  if (pathname === "/dashboard") return "Dashboard Analytics";
  if (pathname === "/dashboard/traces") return "Traces";
  if (pathname.startsWith("/dashboard/traces/") && pathname.split("/").length > 3) return "Trace detail";
  if (pathname === "/admin") return "Admin Workspace";
  if (pathname.includes("/admin/organizations/") && pathname.includes("/projects/")) return "Projet";
  if (pathname.includes("/admin/organizations/")) return "Organisation";
  if (pathname === "/admin/organizations") return "Organisations";
  return "AI Runtime Monitor";
}

export default function Topbar() {
  const pathname = usePathname() ?? "";
  const { theme, toggle } = useTheme();
  const title = pageTitleFromPath(pathname);
  const { capabilities } = useCapabilities();

  const [hasAdminKey, setHasAdminKey] = useState(false);
  const [hasProjectKey, setHasProjectKey] = useState(false);
  const [modalType, setModalType] = useState<"admin" | "project" | null>(null);

  const refreshKeys = () => {
    setHasAdminKey(!!getAdminKey());
    setHasProjectKey(!!window.sessionStorage.getItem(TRACES_KEY));
  };

  useEffect(() => {
    refreshKeys();
    const handleOpenModal = (e: any) => setModalType(e.detail);
    window.addEventListener("airm-keys-updated", refreshKeys);
    window.addEventListener("airm-open-key-modal", handleOpenModal);
    return () => {
      window.removeEventListener("airm-keys-updated", refreshKeys);
      window.removeEventListener("airm-open-key-modal", handleOpenModal);
    };
  }, []);

  return (
    <header className="airm-topbar">
      <h1 className="airm-topbar-title">{title}</h1>
      <div className="airm-topbar-actions">
        <div className="airm-key-badges">
          <button 
            className={`airm-btn airm-btn-xs ${hasProjectKey ? "airm-btn-success-soft" : "airm-btn-ghost"}`}
            onClick={() => setModalType("project")}
          >
            {hasProjectKey ? "✓ Project OK" : "⚠ Project key"}
          </button>
          {capabilities.features.admin && (
            <button 
              className={`airm-btn airm-btn-xs ${hasAdminKey ? "airm-btn-primary-soft" : "airm-btn-ghost"}`}
              onClick={() => setModalType("admin")}
            >
              {hasAdminKey ? "✓ Admin OK" : "⚠ Admin access"}
            </button>
          )}
        </div>

        <button
          type="button"
          className="airm-btn airm-btn-ghost"
          onClick={toggle}
          title={theme === "light" ? "Mode sombre" : "Mode clair"}
          aria-label={theme === "light" ? "Mode sombre" : "Mode clair"}
        >
          {theme === "light" ? "🌙" : "☀️"}
        </button>
      </div>

      <KeyModal 
        isOpen={modalType !== null} 
        onClose={() => setModalType(null)} 
        type={modalType || "project"} 
      />
    </header>
  );
}
