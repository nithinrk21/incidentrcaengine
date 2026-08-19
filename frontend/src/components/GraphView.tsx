import type { InvestigationGraph } from "../types";

interface GraphViewProps {
  graph: InvestigationGraph;
}

export function GraphView({ graph }: GraphViewProps) {
  if (!graph.nodes.length) {
    return <div className="empty-state">No graph relationships were returned for this incident.</div>;
  }

  return (
    <div className="panel graph-panel">
      <div className="panel__header">
        <h3>Investigation graph</h3>
        <p>Direction and relationship labels are arranged to make the incident path easy to scan.</p>
      </div>
      <div className="graph-list">
        {graph.nodes.map((node, index) => (
          <div key={node.id} className={`graph-node graph-node--${node.type} ${node.highlighted ? "is-highlighted" : ""}`}>
            <span className="graph-node__index">{index + 1}</span>
            <div>
              <strong>{node.label}</strong>
              <p>{node.type}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="graph-edges">
        {graph.edges.map((edge, index) => (
          <div key={`${edge.source}-${edge.target}-${index}`} className="graph-edge">
            <span>{edge.relationship}</span>
            <p>
              {edge.source} → {edge.target}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
