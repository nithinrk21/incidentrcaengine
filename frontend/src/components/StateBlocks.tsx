interface MessageProps {
  title: string;
  description: string;
}

export function LoadingState() {
  return (
    <div className="state-block">
      <strong>Loading investigation context…</strong>
      <p>Fetching incidents, dependencies, and deployment signals from IncidentGraph.</p>
    </div>
  );
}

export function ErrorState({ title, description }: MessageProps) {
  return (
    <div className="state-block state-block--error">
      <strong>{title}</strong>
      <p>{description}</p>
    </div>
  );
}

export function EmptyState({ title, description }: MessageProps) {
  return (
    <div className="state-block state-block--empty">
      <strong>{title}</strong>
      <p>{description}</p>
    </div>
  );
}
