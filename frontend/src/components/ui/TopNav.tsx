"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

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

  return (
    <nav className="airm-nav">
      <Link href="/" className="airm-nav-brand">
        AI Runtime Monitor
      </Link>
      <div className="airm-nav-links">
        {navItems.map(({ href, label }) => {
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
