from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


Severity = Literal["critical", "high", "medium", "low"]
IncidentStatus = Literal["active", "monitoring", "resolved"]


class HealthResponse(BaseModel):
    status: str
    database: str
    app: str


class TeamSummary(BaseModel):
    id: str
    name: str
    slack_channel: str | None = None


class ServiceSummary(BaseModel):
    id: str
    name: str
    tier: str
    criticality: str
    team: TeamSummary | None = None


class DeploymentSummary(BaseModel):
    id: str
    version: str
    deployed_at: datetime
    change_summary: str
    service: ServiceSummary
    team: TeamSummary | None = None


class IncidentSummary(BaseModel):
    id: str
    title: str
    severity: Severity
    status: IncidentStatus
    started_at: datetime
    affected_services: list[ServiceSummary] = Field(default_factory=list)


class IncidentDetail(IncidentSummary):
    summary: str | None = None
    scenario: str | None = None
    deployments: list[DeploymentSummary] = Field(default_factory=list)


class IncidentListResponse(BaseModel):
    items: list[IncidentSummary]
    total: int


class ServiceListResponse(BaseModel):
    items: list[ServiceSummary]
    total: int


class DeploymentListResponse(BaseModel):
    items: list[DeploymentSummary]
    total: int


class DependencyPath(BaseModel):
    path: list[str]
    relationship_types: list[str]
    hop_count: int


class BlastRadiusNode(BaseModel):
    service: ServiceSummary
    hop_count: int
    via: list[str] = Field(default_factory=list)


class RelatedIncident(BaseModel):
    incident: IncidentSummary
    score: int
    shared_signals: list[str]


class RootCauseSignal(BaseModel):
    signal_type: str
    summary: str
    confidence: Literal["high", "medium", "low"]
    evidence: list[str]


class InvestigationGraphNode(BaseModel):
    id: str
    label: str
    type: str
    highlighted: bool = False


class InvestigationGraphEdge(BaseModel):
    source: str
    target: str
    relationship: str


class InvestigationGraph(BaseModel):
    nodes: list[InvestigationGraphNode]
    edges: list[InvestigationGraphEdge]


class IncidentInvestigationResponse(BaseModel):
    incident: IncidentDetail
    details: dict[str, Any]
    recent_deployments: list[DeploymentSummary]
    dependency_paths: list[DependencyPath]
    blast_radius: list[BlastRadiusNode]
    related_incidents: list[RelatedIncident]
    root_cause_signals: list[RootCauseSignal]
    graph: InvestigationGraph


class DashboardResponse(BaseModel):
    total_incidents: int
    active_incidents: int
    high_severity_incidents: int
    total_services: int
    recent_incidents: list[IncidentSummary]
    recent_deployments: list[DeploymentSummary]
