"use client";

import { CapabilitiesProvider } from "@/contexts/CapabilitiesContext";

export default function Providers({ children }: { children: React.ReactNode }) {
  return <CapabilitiesProvider>{children}</CapabilitiesProvider>;
}
