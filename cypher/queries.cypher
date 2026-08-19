// Representative IncidentGraph Cypher queries.

// 1. Multi-hop dependency traversal
MATCH path = (start:Service {id: $service_id})-[:DEPENDS_ON*1..4]->(dependency:Service)
WHERE length(path) >= 2
RETURN [node IN nodes(path) | node.name] AS path, length(path) AS hop_count;

// 2. Blast radius
MATCH path = (impacted:Service)-[:DEPENDS_ON*1..4]->(source:Service {id: $service_id})
RETURN impacted.name AS service, min(length(path)) AS hop_count
ORDER BY hop_count ASC;

// 3. Dependency impact from infrastructure/database/technology
MATCH (source {id: $node_id})
MATCH path = (service:Service)-[:RUNS_ON|USES|USES_TECHNOLOGY|DEPENDS_ON*1..5]->(source)
RETURN service.name AS service, length(path) AS hop_count;
