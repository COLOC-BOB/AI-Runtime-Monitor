"use client";

type KpiCardProps = {
  label: string;
  value: React.ReactNode;
  /** Optionnel : accent color (border-left ou dot) */
  accent?: "primary" | "success" | "warning" | "error" | "neutral";
};

/**
 * Carte KPI : grande valeur + petit label, style observability.
 */
export function KpiCard({ label, value, accent }: KpiCardProps) {
  const accentClass = accent ? `airm-kpi-card--${accent}` : "";
  return (
    <div className={`airm-kpi-card ${accentClass}`.trim()}>
      <div className="airm-kpi-label">{label}</div>
      <div className="airm-kpi-value">{value}</div>
    </div>
  );
}
