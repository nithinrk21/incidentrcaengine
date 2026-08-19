from __future__ import annotations

from app.database import Neo4jDatabase
from app.queries import cypher


class GraphRepository:
    def __init__(self, db: Neo4jDatabase) -> None:
        self.db = db

    def health(self) -> dict[str, str]:
        result = self.db.execute_read(cypher.HEALTH_QUERY)
        return result[0] if result else {"status": "unknown"}

    def list_incidents(self) -> list[dict]:
        return [row["incident"] for row in self.db.execute_read(cypher.LIST_INCIDENTS_QUERY)]

    def get_incident(self, incident_id: str) -> dict | None:
        result = self.db.execute_read(cypher.INCIDENT_DETAILS_QUERY, {"incident_id": incident_id})
        return result[0]["incident"] if result else None

    def list_services(self) -> list[dict]:
        return [row["service"] for row in self.db.execute_read(cypher.LIST_SERVICES_QUERY)]

    def get_service(self, service_id: str) -> dict | None:
        result = self.db.execute_read(cypher.SERVICE_DETAILS_QUERY, {"service_id": service_id})
        return result[0]["service"] if result else None

    def get_service_dependencies(self, service_id: str) -> list[dict]:
        return self.db.execute_read(cypher.MULTI_HOP_DEPENDENCIES_QUERY, {"service_id": service_id})

    def get_blast_radius(self, service_id: str) -> list[dict]:
        return [row["blast"] for row in self.db.execute_read(cypher.BLAST_RADIUS_QUERY, {"service_id": service_id})]

    def get_recent_deployments_for_incident(self, incident_id: str) -> list[dict]:
        return [
            row["deployment"]
            for row in self.db.execute_read(
                cypher.RECENT_DEPLOYMENTS_FOR_INCIDENT_QUERY,
                {"incident_id": incident_id},
            )
        ]

    def get_related_incidents(self, incident_id: str) -> list[dict]:
        related_rows: list[dict] = []
        for row in self.db.execute_read(cypher.RELATED_INCIDENTS_QUERY, {"incident_id": incident_id}):
            related = row.get("related")
            incident = related.get("incident") if isinstance(related, dict) else None
            if related and incident and incident.get("id") and related.get("score") is not None:
                related_rows.append(related)
        return related_rows

    def get_root_cause_signals(self, incident_id: str) -> list[dict]:
        return [row["signal"] for row in self.db.execute_read(cypher.ROOT_CAUSE_SIGNALS_QUERY, {"incident_id": incident_id})]

    def get_dependency_impact(self, node_id: str) -> list[dict]:
        return [row["impact"] for row in self.db.execute_read(cypher.DEPENDENCY_IMPACT_QUERY, {"node_id": node_id})]

    def get_service_incidents(self, service_id: str) -> list[dict]:
        return [row["incident"] for row in self.db.execute_read(cypher.SERVICE_INCIDENTS_QUERY, {"service_id": service_id})]

    def list_deployments(self) -> list[dict]:
        return [row["deployment"] for row in self.db.execute_read(cypher.LIST_DEPLOYMENTS_QUERY)]

    def dashboard_summary(self) -> dict:
        result = self.db.execute_read(cypher.DASHBOARD_QUERY)
        return result[0]["summary"] if result else {}
