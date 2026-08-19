import type { IncidentStatus, Severity } from "../types";

interface StatusBadgeProps {
  kind: Severity | IncidentStatus;
}

export function StatusBadge({ kind }: StatusBadgeProps) {
  return <span className={`badge badge--${kind}`}>{kind.replace("-", " ")}</span>;
}
