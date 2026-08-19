from __future__ import annotations

from app.models.schemas import (
    BlastRadiusNode,
    DashboardResponse,
    DependencyPath,
    DeploymentListResponse,
    DeploymentSummary,
    IncidentDetail,
    IncidentInvestigationResponse,
    IncidentListResponse,
    IncidentSummary,
    InvestigationGraph,
    InvestigationGraphEdge,
    InvestigationGraphNode,
    RelatedIncident,
    RootCauseSignal,
    ServiceListResponse,
    ServiceSummary,
)
from app.repositories.graph_repository import GraphRepository


class NotFoundError(RuntimeError):
    """Raised when an entity cannot be found."""


class InvestigationService:
    def __init__(self, repository: GraphRepository) -> None:
        self.repository = repository

    def health(self) -> dict[str, str]:
        return self.repository.health()

    def list_incidents(self) -> IncidentListResponse:
        items = [IncidentSummary.model_validate(item) for item in self.repository.list_incidents()]
        return IncidentListResponse(items=items, total=len(items))

    def get_incident(self, incident_id: str) -> IncidentDetail:
        incident = self.repository.get_incident(incident_id)
        if not incident:
            raise NotFoundError(f"Incident '{incident_id}' was not found.")
        return IncidentDetail.model_validate(incident)

    def list_services(self) -> ServiceListResponse:
        items = [ServiceSummary.model_validate(item) for item in self.repository.list_services()]
        return ServiceListResponse(items=items, total=len(items))

    def get_service(self, service_id: str) -> ServiceSummary:
        service = self.repository.get_service(service_id)
        if not service:
            raise NotFoundError(f"Service '{service_id}' was not found.")
        return ServiceSummary.model_validate(service)

    def get_dependencies(self, service_id: str) -> list[DependencyPath]:
        self.get_service(service_id)
        return [DependencyPath.model_validate(item) for item in self.repository.get_service_dependencies(service_id)]

    def get_blast_radius(self, service_id: str) -> list[BlastRadiusNode]:
        self.get_service(service_id)
        return [BlastRadiusNode.model_validate(item) for item in self.repository.get_blast_radius(service_id)]

    def get_service_incidents(self, service_id: str) -> IncidentListResponse:
        self.get_service(service_id)
        items = [IncidentSummary.model_validate(item) for item in self.repository.get_service_incidents(service_id)]
        return IncidentListResponse(items=items, total=len(items))

    def list_deployments(self) -> DeploymentListResponse:
        items = [DeploymentSummary.model_validate(item) for item in self.repository.list_deployments()]
        return DeploymentListResponse(items=items, total=len(items))

    def get_investigation(self, incident_id: str) -> IncidentInvestigationResponse:
        incident_record = self.repository.get_incident(incident_id)
        if not incident_record:
            raise NotFoundError(f"Incident '{incident_id}' was not found.")

        incident = IncidentDetail.model_validate(incident_record)
        primary_service_id = incident.affected_services[0].id if incident.affected_services else None

        dependency_paths = (
            [DependencyPath.model_validate(item) for item in self.repository.get_service_dependencies(primary_service_id)]
            if primary_service_id
            else []
        )
        blast_radius = (
            [BlastRadiusNode.model_validate(item) for item in self.repository.get_blast_radius(primary_service_id)]
            if primary_service_id
            else []
        )
        deployments = [
            DeploymentSummary.model_validate(item)
            for item in self.repository.get_recent_deployments_for_incident(incident_id)
        ]
        related_incidents = [
            RelatedIncident.model_validate(item)
            for item in self.repository.get_related_incidents(incident_id)
        ]
        root_cause_signals = self._build_root_cause_signals(self.repository.get_root_cause_signals(incident_id))

        graph = self._build_graph(incident, dependency_paths, blast_radius)

        details = {
            "summary": incident_record.get("summary"),
            "scenario": incident_record.get("scenario"),
            "affected_service_ids": [service.id for service in incident.affected_services],
        }

        return IncidentInvestigationResponse(
            incident=incident,
            details=details,
            recent_deployments=deployments,
            dependency_paths=dependency_paths,
            blast_radius=blast_radius,
            related_incidents=related_incidents,
            root_cause_signals=root_cause_signals,
            graph=graph,
        )

    def dashboard(self) -> DashboardResponse:
        summary = self.repository.dashboard_summary()
        recent_incidents = self.list_incidents().items[:5]
        recent_deployments = self.list_deployments().items[:5]
        return DashboardResponse(
            total_incidents=summary.get("total_incidents", 0),
            active_incidents=summary.get("active_incidents", 0),
            high_severity_incidents=summary.get("high_severity_incidents", 0),
            total_services=summary.get("total_services", 0),
            recent_incidents=recent_incidents,
            recent_deployments=recent_deployments,
        )

    @staticmethod
    def _build_root_cause_signals(rows: list[dict]) -> list[RootCauseSignal]:
        signals: list[RootCauseSignal] = []
        for row in rows:
            if row.get("recent_deployments"):
                signals.append(
                    RootCauseSignal(
                        signal_type="recent_deployment",
                        summary=f"{row['service']} had a deployment shortly before the incident.",
                        confidence="high",
                        evidence=[
                            f"Deployment {deployment['id']} at {deployment['deployed_at']}"
                            for deployment in row["recent_deployments"]
                        ],
                    )
                )
            if row.get("dependencies"):
                signals.append(
                    RootCauseSignal(
                        signal_type="dependency_chain",
                        summary=f"{row['service']} relies on downstream services that may have propagated the failure.",
                        confidence="medium",
                        evidence=[f"Dependency: {name}" for name in row["dependencies"]],
                    )
                )
            if row.get("infrastructure") or row.get("databases"):
                evidence = [f"Infrastructure: {name}" for name in row.get("infrastructure", [])]
                evidence.extend(f"Database: {name}" for name in row.get("databases", []))
                signals.append(
                    RootCauseSignal(
                        signal_type="infrastructure_or_data",
                        summary=f"{row['service']} shares infrastructure or data-plane dependencies with other impacted systems.",
                        confidence="medium",
                        evidence=evidence,
                    )
                )
        return signals

    @staticmethod
    def _build_graph(
        incident: IncidentSummary,
        dependency_paths: list[DependencyPath],
        blast_radius: list[BlastRadiusNode],
    ) -> InvestigationGraph:
        nodes: dict[str, InvestigationGraphNode] = {
            incident.id: InvestigationGraphNode(
                id=incident.id,
                label=incident.title,
                type="incident",
                highlighted=True,
            )
        }
        edges: list[InvestigationGraphEdge] = []

        for service in incident.affected_services:
            nodes[service.id] = InvestigationGraphNode(
                id=service.id,
                label=service.name,
                type="service",
                highlighted=True,
            )
            edges.append(
                InvestigationGraphEdge(
                    source=incident.id,
                    target=service.id,
                    relationship="AFFECTED",
                )
            )

        for path in dependency_paths:
            for index, node_name in enumerate(path.path):
                node_id = f"path::{node_name}"
                nodes.setdefault(
                    node_id,
                    InvestigationGraphNode(id=node_id, label=node_name, type="dependency"),
                )
                if index > 0:
                    previous_id = f"path::{path.path[index - 1]}"
                    edges.append(
                        InvestigationGraphEdge(
                            source=previous_id,
                            target=node_id,
                            relationship=path.relationship_types[index - 1],
                        )
                    )

        for blast in blast_radius:
            node_id = blast.service.id
            nodes.setdefault(
                node_id,
                InvestigationGraphNode(
                    id=node_id,
                    label=blast.service.name,
                    type="blast-radius",
                    highlighted=blast.hop_count <= 2,
                ),
            )

        return InvestigationGraph(nodes=list(nodes.values()), edges=edges)
