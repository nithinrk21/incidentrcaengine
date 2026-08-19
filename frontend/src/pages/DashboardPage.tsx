import { Link } from "react-router-dom";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { MetricCard } from "../components/MetricCard";
import { StatusBadge } from "../components/StatusBadge";
import type { DashboardResponse } from "../types";

interface DashboardPageProps {
  data: DashboardResponse;
}

export function DashboardPage({ data }: DashboardPageProps) {
  const chartData = [
    { name: "Active", value: data.active_incidents },
    { name: "High Severity", value: data.high_severity_incidents },
    { name: "Services", value: data.total_services }
  ];

  return (
    <section className="page">
      <div className="hero">
        <div>
          <p className="eyebrow">Synthetic incident intelligence</p>
          <h1>Trace production-style incidents across services, infrastructure, and deployments.</h1>
          <p className="hero__copy">
            IncidentGraph uses a deterministic synthetic architecture so the investigation workflow stays realistic,
            explainable, and stable for the Wexa take-home demo.
          </p>
        </div>
      </div>

      <div className="metrics-grid">
        <MetricCard label="Total incidents" value={data.total_incidents} />
        <MetricCard label="Active incidents" value={data.active_incidents} />
        <MetricCard label="High severity" value={data.high_severity_incidents} />
        <MetricCard label="Services modeled" value={data.total_services} />
      </div>

      <div className="content-grid">
        <article className="panel">
          <div className="panel__header">
            <h2>Current investigation posture</h2>
            <p>A small chart is enough here because it makes incident volume easier to compare at a glance.</p>
          </div>
          <div className="chart-shell">
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={chartData}>
                <XAxis dataKey="name" stroke="#6f6a5e" />
                <YAxis stroke="#6f6a5e" />
                <Tooltip />
                <Bar dataKey="value" fill="#d96c38" radius={[10, 10, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="panel">
          <div className="panel__header">
            <h2>Recent incidents</h2>
            <p>Start with a high-severity incident and jump directly into the investigation workflow.</p>
          </div>
          <div className="stack-list">
            {data.recent_incidents.map((incident) => (
              <Link key={incident.id} to={`/incidents/${incident.id}`} className="list-link">
                <div>
                  <strong>{incident.title}</strong>
                  <p>{new Date(incident.started_at).toLocaleString()}</p>
                </div>
                <StatusBadge kind={incident.severity} />
              </Link>
            ))}
          </div>
        </article>
      </div>

      <article className="panel">
        <div className="panel__header">
          <h2>Recent deployments</h2>
          <p>These records help engineers quickly correlate incidents with nearby change events.</p>
        </div>
        <div className="stack-list">
          {data.recent_deployments.map((deployment) => (
            <div key={deployment.id} className="list-row">
              <div>
                <strong>
                  {deployment.service.name} {deployment.version}
                </strong>
                <p>{deployment.change_summary}</p>
              </div>
              <span>{new Date(deployment.deployed_at).toLocaleString()}</span>
            </div>
          ))}
        </div>
      </article>
    </section>
  );
}
