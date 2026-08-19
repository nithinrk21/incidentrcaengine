import { GraphView } from "../components/GraphView";
import { EmptyState } from "../components/StateBlocks";
import { StatusBadge } from "../components/StatusBadge";
import type { IncidentInvestigationResponse } from "../types";

interface InvestigationPageProps {
  data: IncidentInvestigationResponse;
}

export function InvestigationPage({ data }: InvestigationPageProps) {
  return (
    <section className="page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Incident investigation</p>
          <h1>{data.incident.title}</h1>
          <p>{data.details.summary}</p>
        </div>
        <div className="badge-row">
          <StatusBadge kind={data.incident.severity} />
          <StatusBadge kind={data.incident.status} />
        </div>
      </div>

      <div className="metrics-grid">
        <article className="panel">
          <p>Started</p>
          <strong>{new Date(data.incident.started_at).toLocaleString()}</strong>
        </article>
        <article className="panel">
          <p>Scenario</p>
          <strong>{data.details.scenario ?? "Synthetic platform incident"}</strong>
        </article>
        <article className="panel">
          <p>Affected services</p>
          <strong>{data.incident.affected_services.length}</strong>
        </article>
        <article className="panel">
          <p>Blast radius candidates</p>
          <strong>{data.blast_radius.length}</strong>
        </article>
      </div>

      <div className="content-grid content-grid--wide">
        <article className="panel">
          <div className="panel__header">
            <h2>Recent deployments</h2>
            <p>Deployments within 72 hours of the incident are surfaced as temporal signals.</p>
          </div>
          {data.recent_deployments.length ? (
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
          ) : (
            <EmptyState
              title="No recent deployments"
              description="This synthetic incident does not have a nearby deployment signal."
            />
          )}
        </article>

        <article className="panel">
          <div className="panel__header">
            <h2>Potential root-cause signals</h2>
            <p>These are graph- and time-based signals, not AI-generated root-cause claims.</p>
          </div>
          <div className="stack-list">
            {data.root_cause_signals.map((signal, index) => (
              <div key={`${signal.signal_type}-${index}`} className="signal-card">
                <div className="badge-row">
                  <span className={`badge badge--${signal.confidence}`}>{signal.confidence} confidence</span>
                </div>
                <strong>{signal.summary}</strong>
                <ul>
                  {signal.evidence.map((evidence) => (
                    <li key={evidence}>{evidence}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </article>
      </div>

      <GraphView graph={data.graph} />

      <div className="content-grid content-grid--wide">
        <article className="panel">
          <div className="panel__header">
            <h2>Dependency traversal</h2>
            <p>Each path demonstrates a real 2+ hop graph traversal over service relationships.</p>
          </div>
          <div className="stack-list">
            {data.dependency_paths.map((path, index) => (
              <div key={`${path.path.join("-")}-${index}`} className="path-card">
                <strong>{path.path.join(" → ")}</strong>
                <p>{path.hop_count} hops</p>
              </div>
            ))}
          </div>
        </article>

        <article className="panel">
          <div className="panel__header">
            <h2>Blast radius</h2>
            <p>Services are ordered by hop count so the closest operational risk is visible first.</p>
          </div>
          <div className="stack-list">
            {data.blast_radius.map((node) => (
              <div key={node.service.id} className="list-row">
                <div>
                  <strong>{node.service.name}</strong>
                  <p>{node.service.team?.name ?? "Unowned"}</p>
                </div>
                <span>{node.hop_count} hop(s)</span>
              </div>
            ))}
          </div>
        </article>
      </div>

      <article className="panel">
        <div className="panel__header">
          <h2>Related historical incidents</h2>
          <p>Ranked by shared services, infrastructure, and deployment-target overlap.</p>
        </div>
        {data.related_incidents.length ? (
          <div className="stack-list">
            {data.related_incidents.map((related) => (
              <div key={related.incident.id} className="list-row">
                <div>
                  <strong>{related.incident.title}</strong>
                  <p>{related.shared_signals.join(" • ")}</p>
                </div>
                <span>Score {related.score}</span>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState
            title="No related incidents returned"
            description="The current result set does not share enough graph signals with other incidents."
          />
        )}
      </article>
    </section>
  );
}
