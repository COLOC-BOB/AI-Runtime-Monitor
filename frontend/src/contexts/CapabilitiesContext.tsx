"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  useMemo,
  type ReactNode,
} from "react";

const API_BASE =
  typeof window !== "undefined"
    ? (process.env.NEXT_PUBLIC_API_BASE_URL || "/api")
    : "/api";

export type CapabilitiesFeatures = {
  admin: boolean;
  sso: boolean;
  rbac: boolean;
  alerting: boolean;
  audit_logs: boolean;
  multi_org: boolean;
  advanced_dashboards: boolean;
  export: boolean;
};

export type Capabilities = {
  edition: "community" | "enterprise";
  features: CapabilitiesFeatures;
};

const defaultFeatures: CapabilitiesFeatures = {
  admin: false,
  sso: false,
  rbac: false,
  alerting: false,
  audit_logs: false,
  multi_org: false,
  advanced_dashboards: false,
  export: false,
};

const defaultCapabilities: Capabilities = {
  edition: "community",
  features: defaultFeatures,
};

/** Session cache: avoid refetching /capabilities on provider remount (e.g. navigation). */
let cachedPromise: Promise<Capabilities> | null = null;

function fetchCapabilities(): Promise<Capabilities> {
  if (cachedPromise) return cachedPromise;
  const url = `${API_BASE.replace(/\/$/, "")}/capabilities`;
  cachedPromise = fetch(url, {
    cache: "force-cache",
    headers: { Accept: "application/json" },
  })
    .then((res) => {
      if (!res.ok) throw new Error(String(res.status));
      return res.json();
    })
    .then((data: Capabilities) => ({
      edition: data.edition === "enterprise" ? "enterprise" : "community",
      features: {
        admin: !!data.features?.admin,
        sso: !!data.features?.sso,
        rbac: !!data.features?.rbac,
        alerting: !!data.features?.alerting,
        audit_logs: !!data.features?.audit_logs,
        multi_org: !!data.features?.multi_org,
        advanced_dashboards: !!data.features?.advanced_dashboards,
        export: !!data.features?.export,
      },
    }));
  return cachedPromise;
}

type CapabilitiesContextValue = {
  capabilities: Capabilities;
  loading: boolean;
  error: boolean;
};

const CapabilitiesContext = createContext<CapabilitiesContextValue>({
  capabilities: defaultCapabilities,
  loading: true,
  error: false,
});

export function useCapabilities() {
  const ctx = useContext(CapabilitiesContext);
  if (!ctx) {
    throw new Error("useCapabilities must be used within CapabilitiesProvider");
  }
  return ctx;
}

export function CapabilitiesProvider({ children }: { children: ReactNode }) {
  const [capabilities, setCapabilities] =
    useState<Capabilities>(defaultCapabilities);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    fetchCapabilities()
      .then(setCapabilities)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo(
    () => ({ capabilities, loading, error }),
    [capabilities, loading, error]
  );

  return (
    <CapabilitiesContext.Provider value={value}>
      {children}
    </CapabilitiesContext.Provider>
  );
}
