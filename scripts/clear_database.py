from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "backend"))

from app.config import ConfigError, get_settings  # noqa: E402
from app.database import DatabaseConnectionError, Neo4jDatabase  # noqa: E402


CLEAR_QUERY = """
MATCH (n)
WHERE any(label IN labels(n) WHERE label IN [
  'Service', 'API', 'Database', 'Infrastructure', 'Team',
  'Deployment', 'Incident', 'Technology', 'ExternalDependency'
])
DETACH DELETE n
"""


def main() -> int:
    try:
        settings = get_settings()
        db = Neo4jDatabase(settings)
        db.verify()
        db.execute_write(CLEAR_QUERY)
        db.close()
        print("IncidentGraph synthetic data cleared.")
        return 0
    except (ConfigError, DatabaseConnectionError) as exc:
        print(f"Clear failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
