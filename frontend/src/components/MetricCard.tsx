import type { ReactNode } from "react";

interface MetricCardProps {
  label: string;
  value: string | number;
  detail?: string;
  accent?: ReactNode;
}

export function MetricCard({ label, value, detail, accent }: MetricCardProps) {
  return (
    <article className="panel metric-card">
      <div className="metric-card__header">
        <p>{label}</p>
        {accent}
      </div>
      <strong>{value}</strong>
      {detail ? <span>{detail}</span> : null}
    </article>
  );
}
