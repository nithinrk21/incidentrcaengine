from __future__ import annotations

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.investigation_service import InvestigationService, NotFoundError


class FakeRepository:
    def __init__(self) -> None:
        base_team = {"id": "team-payments", "name": "Payments Platform", "slack_channel": "#payments-platform"}
        self.service = {
            "id": "svc-payment",
            "name": "Payment Service",
            "tier": "tier-1",
            "criticality": "business-critical",
            "team": base_team,
        }
        self.incident = {
            "id": "inc-redis-001",
            "title": "Redis latency cascades through checkout",
            "severity": "critical",
            "status": "active",
            "started_at": datetime(2026, 8, 14, 9, 30, tzinfo=timezone.utc),
            "summary": "Synthetic incident for testing.",
            "scenario": "Redis degradation",
            "affected_services": [self.service],
            "deployments": [],
        }

    def health(self):
        return {"status": "ok"}

    def list_incidents(self):
        return [self.incident]

    def get_incident(self, incident_id: str):
        return self.incident if incident_id == self.incident["id"] else None

    def list_services(self):
        return [self.service]

    def get_service(self, service_id: str):
        return self.service if service_id == self.service["id"] else None

    def get_service_dependencies(self, service_id: str):
        if service_id != self.service["id"]:
            return []
        return [
            {
                "path": ["Payment Service", "Redis Cache", "Checkout Service"],
                "relationship_types": ["DEPENDS_ON", "DEPENDS_ON"],
                "hop_count": 2,
            }
        ]

    def get_blast_radius(self, service_id: str):
        if service_id != self.service["id"]:
            return []
        return [
            {
                "service": {
                    "id": "svc-checkout",
                    "name": "Checkout Service",
                    "tier": "tier-1",
                    "criticality": "business-critical",
                    "team": self.service["team"],
                },
                "hop_count": 1,
                "via": ["Checkout Service", "Payment Service"],
            }
        ]

    def get_recent_deployments_for_incident(self, incident_id: str):
        return []

    def get_related_incidents(self, incident_id: str):
        return []

    def get_root_cause_signals(self, incident_id: str):
        return [
            {
                "incident_id": incident_id,
                "service": "Payment Service",
                "recent_deployments": [],
                "dependencies": ["Redis Cache"],
                "infrastructure": ["redis-prod-01"],
                "databases": [],
            }
        ]

    def get_dependency_impact(self, node_id: str):
        return []

    def get_service_incidents(self, service_id: str):
        return [self.incident] if service_id == self.service["id"] else []

    def list_deployments(self):
        return []

    def dashboard_summary(self):
        return {
            "total_incidents": 1,
            "active_incidents": 1,
            "high_severity_incidents": 1,
            "total_services": 1,
        }


@pytest.fixture
def client():
    service = InvestigationService(FakeRepository())
    app = create_app(service_override=service)
    return TestClient(app)
