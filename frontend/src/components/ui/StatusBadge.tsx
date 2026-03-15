"use client";

type Variant = "success" | "error" | "warning" | "neutral" | "running";

const variantClass: Record<Variant, string> = {
  success: "airm-badge-success",
  error: "airm-badge-error",
  warning: "airm-badge-warning",
  neutral: "airm-badge-neutral",
  running: "airm-badge-running",
};

function statusToVariant(status: string): Variant {
  const s = status?.toLowerCase() ?? "";
  if (s === "success" || s === "completed" || s === "ended") return "success";
  if (s === "error" || s === "failed") return "error";
  if (s === "timeout" || s === "cancelled") return "warning";
  if (s === "running" || s === "pending") return "running";
  return "neutral";
}

type StatusBadgeProps = {
  status: string;
  variant?: Variant;
};

/**
 * Status badge (trace, span, event).
 */
export function StatusBadge({ status, variant }: StatusBadgeProps) {
  const v = variant ?? statusToVariant(status);
  return <span className={`airm-badge ${variantClass[v]}`}>{status}</span>;
}
