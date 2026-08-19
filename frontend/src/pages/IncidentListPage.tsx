import { useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { StatusBadge } from "../components/StatusBadge";
import type { IncidentSummary } from "../types";

interface IncidentListPageProps {
  incidents: IncidentSummary[];
}

export function IncidentListPage({ incidents }: IncidentListPageProps) {
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("all");
  const [status, setStatus] = useState("all");

  const filtered = useMemo(() => {
    return incidents
      .filter((incident) => {
        const matchesSearch =
          incident.title.toLowerCase().includes(search.toLowerCase()) ||
          incident.id.toLowerCase().includes(search.toLowerCase());
        const matchesSeverity = severity === "all" || incident.severity === severity;
        const matchesStatus = status === "all" || incident.status === status;
        return matchesSearch && matchesSeverity && matchesStatus;
      })
      .sort((a, b) => new Date(b.started_at).getTime() - new Date(a.started_at).getTime());
  }, [incidents, search, severity, status]);

  return (
    <section className="page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Incident queue</p>
          <h1>Browse synthetic incidents with filters that match how engineers triage in practice.</h1>
        </div>
      </div>

      <div className="panel filter-bar">
        <input
          aria-label="Search incidents"
          placeholder="Search by incident title or ID"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
        <select aria-label="Filter by severity" value={severity} onChange={(event) => setSeverity(event.target.value)}>
          <option value="all">All severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <select aria-label="Filter by status" value={status} onChange={(event) => setStatus(event.target.value)}>
          <option value="all">All statuses</option>
          <option value="active">Active</option>
          <option value="monitoring">Monitoring</option>
          <option value="resolved">Resolved</option>
        </select>
      </div>

      <div className="incident-list">
        {filtered.map((incident) => (
          <Link key={incident.id} to={`/incidents/${incident.id}`} className="panel incident-card">
            <div className="incident-card__main">
              <div className="incident-card__labels">
                <StatusBadge kind={incident.severity} />
                <StatusBadge kind={incident.status} />
              </div>
              <h2>{incident.title}</h2>
              <p>{incident.id}</p>
            </div>
            <div className="incident-card__meta">
              <span>{new Date(incident.started_at).toLocaleString()}</span>
              <strong>{incident.affected_services.map((service) => service.name).join(", ")}</strong>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
