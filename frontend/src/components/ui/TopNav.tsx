"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCapabilities } from "@/contexts/CapabilitiesContext";

/**
 * Barre de navigation principale — style SaaS observability.
 */
const navItems = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/dashboard/traces", label: "Traces" },
  { href: "/admin", label: "Admin" },
];

export default function TopNav() {
  const pathname = usePathname() ?? "";
  const { capabilities } = useCapabilities();
  const items = navItems.filter(
    (item) => item.href !== "/admin" || capabilities.features.admin
  );

  return (
    <nav className="airm-nav">
      <Link href="/" className="airm-nav-brand">
        AI Runtime Monitor
      </Link>
      <div className="airm-nav-links">
        {items.map(({ href, label }) => {
          const isActive =
            pathname === href || (href !== "/" && pathname.startsWith(href + "/"));
          return (
            <Link
              key={href}
              href={href}
              className={isActive ? "airm-nav-active" : undefined}
            >
              {label}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
