"use client";

type StatCardProps = {
  label: string;
  value: React.ReactNode;
};

/**
 * KPI card — dashboard observability style.
 */
export function StatCard({ label, value }: StatCardProps) {
  return (
    <div className="airm-stat-card">
      <div className="airm-stat-label">{label}</div>
      <div className="airm-stat-value">{value}</div>
    </div>
  );
}
