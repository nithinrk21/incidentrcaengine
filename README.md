# IncidentGraph

IncidentGraph is a graph-based incident investigation and dependency intelligence platform for the Wexa AI take-home assignment. It helps engineers investigate synthetic production incidents by tracing relationships between incidents, services, dependencies, deployments, infrastructure, teams, and historical failures.

## Project Overview

The application models a realistic but fully synthetic microservice environment in CognoDB using openCypher. Engineers can start from a high-severity incident, inspect affected services, correlate recent deployments, traverse multi-hop dependencies, estimate blast radius, review potential root-cause signals, and compare related historical incidents.

## Problem Statement

Incident investigations are inherently relationship-heavy. A single outage often spans service dependencies, database pressure, infrastructure placement, recent deployments, and ownership boundaries. IncidentGraph is designed to make those relationships first-class so engineers can move from symptom to system context quickly.

## Why A Graph Database?

This problem can absolutely be modeled in a relational database, but graph traversal is a more natural fit for the investigation workflow here.

- Multi-hop dependency traversal: services frequently depend on other services several hops away, and variable-length `DEPENDS_ON` paths are a core part of incident analysis.
- Variable-length paths: blast-radius analysis needs to answer “what is affected within 1, 2, 3, or 4 hops?” without building increasingly awkward recursive join logic.
- Relationship-centric investigation: deployments, ownership, service calls, infrastructure placement, and historical incident overlap are all edge-heavy questions.
- Blast-radius analysis: graph paths make it straightforward to identify upstream consumers or downstream dependencies by distance.
- Connected historical incidents: related incidents can be ranked by shared services, infrastructure, or deployment targets rather than by simple row similarity.
- Infrastructure and service relationships: queries that traverse from infrastructure or technology to impacted services across several relationship types are much easier to express as graph patterns.

## Architecture

```mermaid
flowchart TD
  FE[React + TypeScript + Vite]
  API[FastAPI]
  Driver[Official Neo4j Python Driver]
  DB[CognoDB Cloud / Bolt / openCypher]

  FE --> API
  API --> Driver
  Driver --> DB
```

More detail is available in [docs/architecture.md](./docs/architecture.md).

## Graph Data Model

### Node Labels

- `Service`
- `API`
- `Database`
- `Infrastructure`
- `Team`
- `Deployment`
- `Incident`
- `Technology`
- `ExternalDependency`

### Key Relationships

- `(:Service)-[:DEPENDS_ON]->(:Service)`
- `(:Service)-[:EXPOSES]->(:API)`
- `(:Service)-[:CALLS]->(:API)`
- `(:Service)-[:USES]->(:Database)`
- `(:Service)-[:RUNS_ON]->(:Infrastructure)`
- `(:Service)-[:OWNED_BY]->(:Team)`
- `(:Service)-[:USES_TECHNOLOGY]->(:Technology)`
- `(:Deployment)-[:DEPLOYED_TO]->(:Service)`
- `(:Incident)-[:AFFECTED]->(:Service)`
- `(:Incident)-[:CAUSED_BY]->(:Deployment)`
- `(:Incident)-[:RELATED_TO]->(:Incident)`
- `(:Incident)-[:INVOLVED]->(:Service)`
- `(:Database)-[:HOSTED_ON]->(:Infrastructure)`
- `(:ExternalDependency)-[:PROVIDES]->(:API)`

### Diagram

```mermaid
graph TD
  Incident -->|AFFECTED| Service
  Incident -->|CAUSED_BY| Deployment
  Incident -->|RELATED_TO| Incident
  Deployment -->|DEPLOYED_TO| Service
  Service -->|DEPENDS_ON| Service
  Service -->|EXPOSES| API
  Service -->|CALLS| API
  Service -->|USES| Database
  Service -->|RUNS_ON| Infrastructure
  Service -->|OWNED_BY| Team
  Service -->|USES_TECHNOLOGY| Technology
  Database -->|HOSTED_ON| Infrastructure
  ExternalDependency -->|PROVIDES| API
```

### Important Properties

- `Service`: `id`, `name`, `tier`, `criticality`, `domain`
- `Incident`: `id`, `title`, `severity`, `status`, `started_at`, `scenario`, `summary`
- `Deployment`: `id`, `version`, `deployed_at`, `change_summary`
- `Team`: `id`, `name`, `slack_channel`
- `Infrastructure`: `id`, `name`, `category`, `region`

## Dataset

The dataset is synthetic, deterministic, and intentionally designed to feel like a realistic mid-sized platform. It does not represent real production data.

The seed process creates a connected environment with:

- 32 services
- 24 APIs
- 10 databases
- 14 infrastructure nodes
- 7 teams
- 12 technologies
- 64 deployments
- 56 incidents
- several hundred typed relationships

The scenarios include Redis degradation, PostgreSQL saturation, bad deployments, Kafka lag, external provider outages, infrastructure failures, and API timeout cascades.

## Main Cypher Queries

The main queries live in [backend/app/queries/cypher.py](./backend/app/queries/cypher.py) with parameterized inputs throughout.

- Multi-hop traversal: walks `DEPENDS_ON*1..4` paths to surface 2+ hop dependencies.
- Blast radius: reverses dependency direction to find services that depend on an affected service and sorts by nearest hop count.
- Recent deployments: looks for deployments within a 72-hour window before an incident.
- Related historical incidents: scores shared services, infrastructure, and deployment targets.
- Potential root-cause signals: combines recent deployments, dependencies, infrastructure, and data-plane context without claiming true AI RCA.
- Dependency impact: traverses from infrastructure, database, or technology nodes through multiple relationship types to find affected services.

## Local Setup

### Backend

```powershell
cd incidentgraph
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
```

### Frontend

```powershell
cd incidentgraph\frontend
npm install
```

## Environment Variables

Create `incidentgraph/.env` from `.env.example` and set:

```env
COGNODB_URI=
COGNODB_USERNAME=cognodb
COGNODB_PASSWORD=
```

Do not commit `.env`. The project ignores it by default.

## Seed Database

```powershell
cd incidentgraph
python scripts\clear_database.py
python scripts\seed_database.py
python scripts\verify_database.py
```

## Run Application

### Backend

```powershell
cd incidentgraph\backend
uvicorn app.main:app --reload
```

### Frontend

```powershell
cd incidentgraph\frontend
npm run dev
```

## Testing

```powershell
cd incidentgraph\backend
pytest
```

Unit-style API tests use a fake repository so they can run without CognoDB credentials. Database verification should be done separately with the seed and verify scripts.

## Screenshots

Add final UI screenshots here before submission.

## Demo

Add the hosted demo URL here before submission.
