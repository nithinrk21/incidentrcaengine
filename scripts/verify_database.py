from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "backend"))

from app.config import ConfigError, get_settings  # noqa: E402
from app.database import DatabaseConnectionError, Neo4jDatabase  # noqa: E402
from app.repositories.graph_repository import GraphRepository  # noqa: E402
from app.services.investigation_service import InvestigationService  # noqa: E402


def main() -> int:
    try:
        settings = get_settings()
        db = Neo4jDatabase(settings)
        db.verify()
        service = InvestigationService(GraphRepository(db))

        dashboard = service.dashboard()
        incidents = service.list_incidents()
        print("Verification summary")
        print(f"Total incidents: {dashboard.total_incidents}")
        print(f"Total services: {dashboard.total_services}")
        print(f"Recent incidents returned: {len(dashboard.recent_incidents)}")

        if incidents.items:
            investigation = service.get_investigation(incidents.items[0].id)
            print(f"Sample incident: {investigation.incident.title}")
            print(f"Dependency paths: {len(investigation.dependency_paths)}")
            print(f"Blast radius nodes: {len(investigation.blast_radius)}")

        db.close()
        return 0
    except (ConfigError, DatabaseConnectionError) as exc:
        print(f"Verification failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
