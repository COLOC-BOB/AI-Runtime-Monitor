"use client";

import Link from "next/link";

type PageHeaderProps = {
  title: string;
  /** Content below the title (breadcrumb, description). */
  children?: React.ReactNode;
};

/**
 * Page header — clear typography, subtle breadcrumb.
 */
export function PageHeader({ title, children }: PageHeaderProps) {
  return (
    <header className="airm-page-header">
      <h1>{title}</h1>
      {children && <div className="airm-breadcrumb">{children}</div>}
    </header>
  );
}

/**
 * "Back to …" link for breadcrumb.
 */
export function BackLink({ href, children }: { href: string; children: React.ReactNode }) {
  return <Link href={href}>{children}</Link>;
}
