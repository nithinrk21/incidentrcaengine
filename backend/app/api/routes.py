from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import ServiceDependency
from app.models.schemas import (
    DashboardResponse,
    DeploymentListResponse,
    HealthResponse,
    IncidentDetail,
    IncidentInvestigationResponse,
    IncidentListResponse,
    ServiceListResponse,
    ServiceSummary,
)
from app.services.investigation_service import InvestigationService

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(service: InvestigationService = ServiceDependency) -> HealthResponse:
    result = service.health()
    return HealthResponse(status="ok", database=result.get("status", "ok"), app="IncidentGraph API")


@router.get("/api/dashboard", response_model=DashboardResponse)
def dashboard(service: InvestigationService = ServiceDependency) -> DashboardResponse:
    return service.dashboard()


@router.get("/api/incidents", response_model=IncidentListResponse)
def list_incidents(service: InvestigationService = ServiceDependency) -> IncidentListResponse:
    return service.list_incidents()


@router.get("/api/incidents/{incident_id}", response_model=IncidentDetail)
def get_incident(incident_id: str, service: InvestigationService = ServiceDependency) -> IncidentDetail:
    return service.get_incident(incident_id)


@router.get("/api/incidents/{incident_id}/investigation", response_model=IncidentInvestigationResponse)
def get_investigation(
    incident_id: str,
    service: InvestigationService = ServiceDependency,
) -> IncidentInvestigationResponse:
    return service.get_investigation(incident_id)


@router.get("/api/services", response_model=ServiceListResponse)
def list_services(service: InvestigationService = ServiceDependency) -> ServiceListResponse:
    return service.list_services()


@router.get("/api/services/{service_id}", response_model=ServiceSummary)
def get_service(service_id: str, service: InvestigationService = ServiceDependency) -> ServiceSummary:
    return service.get_service(service_id)


@router.get("/api/services/{service_id}/dependencies")
def get_dependencies(service_id: str, service: InvestigationService = ServiceDependency) -> list[dict]:
    return [item.model_dump() for item in service.get_dependencies(service_id)]


@router.get("/api/services/{service_id}/blast-radius")
def get_blast_radius(service_id: str, service: InvestigationService = ServiceDependency) -> list[dict]:
    return [item.model_dump() for item in service.get_blast_radius(service_id)]


@router.get("/api/services/{service_id}/incidents", response_model=IncidentListResponse)
def get_service_incidents(
    service_id: str,
    service: InvestigationService = ServiceDependency,
) -> IncidentListResponse:
    return service.get_service_incidents(service_id)


@router.get("/api/deployments", response_model=DeploymentListResponse)
def list_deployments(service: InvestigationService = ServiceDependency) -> DeploymentListResponse:
    return service.list_deployments()


@router.get("/api/impact/{node_id}")
def get_dependency_impact(node_id: str, service: InvestigationService = ServiceDependency) -> list[dict]:
    return [item for item in service.repository.get_dependency_impact(node_id)]
