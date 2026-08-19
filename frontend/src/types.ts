export type Severity = "critical" | "high" | "medium" | "low";
export type IncidentStatus = "active" | "monitoring" | "resolved";

export interface TeamSummary {
  id: string;
  name: string;
  slack_channel?: string | null;
}

export interface ServiceSummary {
  id: string;
  name: string;
  tier: string;
  criticality: string;
  team?: TeamSummary | null;
}

export interface IncidentSummary {
  id: string;
  title: string;
  severity: Severity;
  status: IncidentStatus;
  started_at: string;
  affected_services: ServiceSummary[];
}

export interface DeploymentSummary {
  id: string;
  version: string;
  deployed_at: string;
  change_summary: string;
  service: ServiceSummary;
  team?: TeamSummary | null;
}

export interface DependencyPath {
  path: string[];
  relationship_types: string[];
  hop_count: number;
}

export interface BlastRadiusNode {
  service: ServiceSummary;
  hop_count: number;
  via: string[];
}

export interface RelatedIncident {
  incident: IncidentSummary;
  score: number;
  shared_signals: string[];
}

export interface RootCauseSignal {
  signal_type: string;
  summary: string;
  confidence: "high" | "medium" | "low";
  evidence: string[];
}

export interface InvestigationGraphNode {
  id: string;
  label: string;
  type: string;
  highlighted: boolean;
}

export interface InvestigationGraphEdge {
  source: string;
  target: string;
  relationship: string;
}

export interface InvestigationGraph {
  nodes: InvestigationGraphNode[];
  edges: InvestigationGraphEdge[];
}

export interface IncidentInvestigationResponse {
  incident: IncidentSummary;
  details: {
    summary?: string;
    scenario?: string;
    affected_service_ids: string[];
  };
  recent_deployments: DeploymentSummary[];
  dependency_paths: DependencyPath[];
  blast_radius: BlastRadiusNode[];
  related_incidents: RelatedIncident[];
  root_cause_signals: RootCauseSignal[];
  graph: InvestigationGraph;
}

export interface DashboardResponse {
  total_incidents: number;
  active_incidents: number;
  high_severity_incidents: number;
  total_services: number;
  recent_incidents: IncidentSummary[];
  recent_deployments: DeploymentSummary[];
}

export interface ListResponse<T> {
  items: T[];
  total: number;
}
