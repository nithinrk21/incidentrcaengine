# IncidentGraph Architecture

```mermaid
flowchart TD
  UI[React + TypeScript Frontend]
  API[FastAPI Backend]
  Driver[Official Neo4j Python Driver]
  DB[CognoDB Cloud / openCypher]

  UI --> API
  API --> Driver
  Driver --> DB
```

## Notes

- The frontend is optimized around incident investigation rather than generic CRUD.
- The backend keeps Cypher in a dedicated query layer and exposes typed REST responses.
- The dataset is synthetic but deterministic so the investigation workflow is stable for demos and interviews.
