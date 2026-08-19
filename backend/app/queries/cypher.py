from __future__ import annotations

# All user-controlled values are passed as parameters by the repository layer.

HEALTH_QUERY = """
RETURN 'ok' AS status
"""

LIST_INCIDENTS_QUERY = """
MATCH (i:Incident)
OPTIONAL MATCH (i)-[:AFFECTED]->(s:Service)
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
WITH i, collect(DISTINCT {
  id: s.id,
  name: s.name,
  tier: s.tier,
  criticality: s.criticality,
  team: CASE WHEN t IS NULL THEN NULL ELSE {
    id: t.id,
    name: t.name,
    slack_channel: t.slack_channel
  } END
}) AS affected_services
RETURN {
  id: i.id,
  title: i.title,
  severity: i.severity,
  status: i.status,
  started_at: i.started_at,
  affected_services: [svc IN affected_services WHERE svc.id IS NOT NULL]
} AS incident
ORDER BY incident.started_at DESC
"""

INCIDENT_DETAILS_QUERY = """
MATCH (i:Incident {id: $incident_id})
OPTIONAL MATCH (i)-[:AFFECTED]->(s:Service)
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
OPTIONAL MATCH (i)-[:CAUSED_BY]->(d:Deployment)-[:DEPLOYED_TO]->(ds:Service)
OPTIONAL MATCH (ds)-[:OWNED_BY]->(dt:Team)
WITH i,
     collect(DISTINCT {
       id: s.id,
       name: s.name,
       tier: s.tier,
       criticality: s.criticality,
       team: CASE WHEN t IS NULL THEN NULL ELSE {
         id: t.id,
         name: t.name,
         slack_channel: t.slack_channel
       } END
     }) AS affected_services,
     collect(DISTINCT CASE WHEN d IS NULL THEN NULL ELSE {
       id: d.id,
       version: d.version,
       deployed_at: d.deployed_at,
       change_summary: d.change_summary,
       service: {
         id: ds.id,
         name: ds.name,
         tier: ds.tier,
         criticality: ds.criticality,
         team: CASE WHEN dt IS NULL THEN NULL ELSE {
           id: dt.id,
           name: dt.name,
           slack_channel: dt.slack_channel
         } END
       },
       team: CASE WHEN dt IS NULL THEN NULL ELSE {
         id: dt.id,
         name: dt.name,
         slack_channel: dt.slack_channel
       } END
     } END) AS deployments
RETURN {
  id: i.id,
  title: i.title,
  severity: i.severity,
  status: i.status,
  started_at: i.started_at,
  summary: i.summary,
  scenario: i.scenario,
  affected_services: [svc IN affected_services WHERE svc.id IS NOT NULL],
  deployments: [dep IN deployments WHERE dep.id IS NOT NULL]
} AS incident
"""

LIST_SERVICES_QUERY = """
MATCH (s:Service)
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
RETURN {
  id: s.id,
  name: s.name,
  tier: s.tier,
  criticality: s.criticality,
  team: CASE WHEN t IS NULL THEN NULL ELSE {
    id: t.id,
    name: t.name,
    slack_channel: t.slack_channel
  } END
} AS service
ORDER BY service.name ASC
"""

SERVICE_DETAILS_QUERY = """
MATCH (s:Service {id: $service_id})
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
RETURN {
  id: s.id,
  name: s.name,
  tier: s.tier,
  criticality: s.criticality,
  team: CASE WHEN t IS NULL THEN NULL ELSE {
    id: t.id,
    name: t.name,
    slack_channel: t.slack_channel
  } END
} AS service
"""

MULTI_HOP_DEPENDENCIES_QUERY = """
MATCH path = (start:Service {id: $service_id})-[:DEPENDS_ON*1..4]->(dependency:Service)
WHERE length(path) >= 2
RETURN
  [node IN nodes(path) | node.name] AS path,
  [rel IN relationships(path) | type(rel)] AS relationship_types,
  length(path) AS hop_count
ORDER BY hop_count ASC
"""

BLAST_RADIUS_QUERY = """
MATCH path = (impacted:Service)-[:DEPENDS_ON*1..4]->(source:Service {id: $service_id})
OPTIONAL MATCH (impacted)-[:OWNED_BY]->(team:Team)
WITH impacted, team, min(length(path)) AS hop_count,
     head(collect([node IN nodes(path) | node.name])) AS via
RETURN {
  service: {
    id: impacted.id,
    name: impacted.name,
    tier: impacted.tier,
    criticality: impacted.criticality,
    team: CASE WHEN team IS NULL THEN NULL ELSE {
      id: team.id,
      name: team.name,
      slack_channel: team.slack_channel
    } END
  },
  hop_count: hop_count,
  via: via
} AS blast
ORDER BY blast.hop_count ASC, blast.service.name ASC
"""

RECENT_DEPLOYMENTS_FOR_INCIDENT_QUERY = """
MATCH (i:Incident {id: $incident_id})-[:AFFECTED]->(s:Service)
MATCH (d:Deployment)-[:DEPLOYED_TO]->(s)
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
WHERE d.deployed_at <= i.started_at
  AND datetime(d.deployed_at) >= datetime(i.started_at) - duration({hours: 72})
RETURN {
  id: d.id,
  version: d.version,
  deployed_at: d.deployed_at,
  change_summary: d.change_summary,
  service: {
    id: s.id,
    name: s.name,
    tier: s.tier,
    criticality: s.criticality,
    team: CASE WHEN t IS NULL THEN NULL ELSE {
      id: t.id,
      name: t.name,
      slack_channel: t.slack_channel
    } END
  },
  team: CASE WHEN t IS NULL THEN NULL ELSE {
    id: t.id,
    name: t.name,
    slack_channel: t.slack_channel
  } END
} AS deployment
ORDER BY deployment.deployed_at DESC
"""

RELATED_INCIDENTS_QUERY = """
MATCH (target:Incident {id: $incident_id})-[:AFFECTED]->(service:Service)
OPTIONAL MATCH (service)-[:RUNS_ON]->(infra:Infrastructure)
OPTIONAL MATCH (target)-[:CAUSED_BY]->(dep:Deployment)-[:DEPLOYED_TO]->(depService:Service)
MATCH (candidate:Incident)-[:AFFECTED]->(candidateService:Service)
WHERE candidate.id <> target.id
OPTIONAL MATCH (candidateService)-[:RUNS_ON]->(candidateInfra:Infrastructure)
OPTIONAL MATCH (candidate)-[:CAUSED_BY]->(candidateDep:Deployment)-[:DEPLOYED_TO]->(candidateDepService:Service)
WITH target, candidate,
     collect(DISTINCT service.id) AS target_services,
     collect(DISTINCT infra.id) AS target_infra,
     collect(DISTINCT depService.id) AS target_deploy_services,
     collect(DISTINCT candidateService.id) AS candidate_services,
     collect(DISTINCT candidateInfra.id) AS candidate_infra,
     collect(DISTINCT candidateDepService.id) AS candidate_deploy_services
WITH candidate,
     [id IN candidate_services WHERE id IN target_services] AS shared_services,
     [id IN candidate_infra WHERE id IN target_infra] AS shared_infra,
     [id IN candidate_deploy_services WHERE id IN target_deploy_services] AS shared_deploy
WITH candidate,
     size(shared_services) * 3 + size(shared_infra) * 2 + size(shared_deploy) AS score,
     shared_services,
     shared_infra,
     shared_deploy
WHERE score > 0
OPTIONAL MATCH (candidate)-[:AFFECTED]->(affectedService:Service)
OPTIONAL MATCH (affectedService)-[:OWNED_BY]->(team:Team)
WITH candidate, score, shared_services, shared_infra, shared_deploy,
     collect(DISTINCT CASE WHEN affectedService IS NULL THEN NULL ELSE {
       id: affectedService.id,
       name: affectedService.name,
       tier: affectedService.tier,
       criticality: affectedService.criticality,
       team: CASE WHEN team IS NULL THEN NULL ELSE {
         id: team.id,
         name: team.name,
         slack_channel: team.slack_channel
       } END
     } END) AS affected_services
RETURN {
  incident: {
    id: candidate.id,
    title: candidate.title,
    severity: candidate.severity,
    status: candidate.status,
    started_at: candidate.started_at,
    affected_services: [svc IN affected_services WHERE svc.id IS NOT NULL]
  },
  score: score,
  shared_signals: [x IN (
    [name IN shared_services | 'shared service: ' + name] +
    [name IN shared_infra | 'shared infrastructure: ' + name] +
    [name IN shared_deploy | 'shared deployment target: ' + name]
  ) WHERE x IS NOT NULL]
} AS related
ORDER BY related.score DESC, related.incident.started_at DESC
LIMIT 8
"""

ROOT_CAUSE_SIGNALS_QUERY = """
MATCH (i:Incident {id: $incident_id})-[:AFFECTED]->(s:Service)
OPTIONAL MATCH (i)-[:CAUSED_BY]->(d:Deployment)-[:DEPLOYED_TO]->(s)
OPTIONAL MATCH (s)-[:DEPENDS_ON]->(dependency:Service)
OPTIONAL MATCH (s)-[:RUNS_ON]->(infra:Infrastructure)
OPTIONAL MATCH (s)-[:USES]->(db:Database)
WITH i, s,
     collect(DISTINCT dependency.name) AS dependencies,
     collect(DISTINCT infra.name) AS infrastructure,
     collect(DISTINCT db.name) AS databases,
     collect(DISTINCT CASE WHEN d IS NULL THEN NULL ELSE {
       id: d.id,
       version: d.version,
       deployed_at: d.deployed_at
     } END) AS deployments
RETURN {
  incident_id: i.id,
  service: s.name,
  recent_deployments: [dep IN deployments WHERE dep.id IS NOT NULL],
  dependencies: [dep IN dependencies WHERE dep IS NOT NULL],
  infrastructure: [node IN infrastructure WHERE node IS NOT NULL],
  databases: [node IN databases WHERE node IS NOT NULL]
} AS signal
"""

DEPENDENCY_IMPACT_QUERY = """
MATCH (source {id: $node_id})
WHERE source:Infrastructure OR source:Database OR source:Technology
MATCH path = (service:Service)-[:RUNS_ON|USES|USES_TECHNOLOGY|DEPENDS_ON*1..5]->(source)
OPTIONAL MATCH (service)-[:OWNED_BY]->(team:Team)
RETURN {
  service: {
    id: service.id,
    name: service.name,
    tier: service.tier,
    criticality: service.criticality,
    team: CASE WHEN team IS NULL THEN NULL ELSE {
      id: team.id,
      name: team.name,
      slack_channel: team.slack_channel
    } END
  },
  hop_count: length(path),
  via: [node IN nodes(path) | coalesce(node.name, node.id)]
} AS impact
ORDER BY impact.hop_count ASC, impact.service.name ASC
"""

SERVICE_INCIDENTS_QUERY = """
MATCH (i:Incident)-[:AFFECTED]->(s:Service {id: $service_id})
OPTIONAL MATCH (i)-[:AFFECTED]->(affected:Service)
OPTIONAL MATCH (affected)-[:OWNED_BY]->(t:Team)
RETURN {
  id: i.id,
  title: i.title,
  severity: i.severity,
  status: i.status,
  started_at: i.started_at,
  affected_services: collect(DISTINCT {
    id: affected.id,
    name: affected.name,
    tier: affected.tier,
    criticality: affected.criticality,
    team: CASE WHEN t IS NULL THEN NULL ELSE {
      id: t.id,
      name: t.name,
      slack_channel: t.slack_channel
    } END
  })
} AS incident
ORDER BY incident.started_at DESC
"""

LIST_DEPLOYMENTS_QUERY = """
MATCH (d:Deployment)-[:DEPLOYED_TO]->(s:Service)
OPTIONAL MATCH (s)-[:OWNED_BY]->(t:Team)
RETURN {
  id: d.id,
  version: d.version,
  deployed_at: d.deployed_at,
  change_summary: d.change_summary,
  service: {
    id: s.id,
    name: s.name,
    tier: s.tier,
    criticality: s.criticality,
    team: CASE WHEN t IS NULL THEN NULL ELSE {
      id: t.id,
      name: t.name,
      slack_channel: t.slack_channel
    } END
  },
  team: CASE WHEN t IS NULL THEN NULL ELSE {
    id: t.id,
    name: t.name,
    slack_channel: t.slack_channel
  } END
} AS deployment
ORDER BY deployment.deployed_at DESC
LIMIT 50
"""

DASHBOARD_QUERY = """
MATCH (i:Incident)
WITH count(i) AS total_incidents,
     sum(CASE WHEN i.status = 'active' THEN 1 ELSE 0 END) AS active_incidents,
     sum(CASE WHEN i.severity IN ['critical', 'high'] THEN 1 ELSE 0 END) AS high_severity_incidents
MATCH (s:Service)
WITH total_incidents, active_incidents, high_severity_incidents, count(s) AS total_services
RETURN {
  total_incidents: total_incidents,
  active_incidents: active_incidents,
  high_severity_incidents: high_severity_incidents,
  total_services: total_services
} AS summary
"""
