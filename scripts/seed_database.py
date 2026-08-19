from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "backend"))

from app.config import ConfigError, get_settings  # noqa: E402
from app.database import DatabaseConnectionError, Neo4jDatabase  # noqa: E402


UPSERT_NODE_QUERY = """
UNWIND $rows AS row
MERGE (n:`%LABEL%` {id: row.id})
SET n += row
"""

UPSERT_RELATIONSHIP_QUERY = """
UNWIND $rows AS row
MATCH (source {id: row.source_id})
MATCH (target {id: row.target_id})
MERGE (source)-[r:%REL_TYPE%]->(target)
SET r += row.properties
"""

COUNT_QUERY = """
MATCH (n)
WHERE any(label IN labels(n) WHERE label IN [
  'Service', 'API', 'Database', 'Infrastructure', 'Team',
  'Deployment', 'Incident', 'Technology', 'ExternalDependency'
])
RETURN labels(n)[0] AS label, count(*) AS count
ORDER BY label
"""

REL_COUNT_QUERY = """
MATCH ()-[r]->()
RETURN count(r) AS count
"""


def build_dataset() -> dict[str, list[dict]]:
    base_time = datetime(2026, 8, 1, 9, 0, tzinfo=timezone.utc)

    teams = [
        {"id": "team-edge", "name": "Edge Platform", "slack_channel": "#edge-platform"},
        {"id": "team-commerce", "name": "Commerce Core", "slack_channel": "#commerce-core"},
        {"id": "team-payments", "name": "Payments Platform", "slack_channel": "#payments-platform"},
        {"id": "team-fulfillment", "name": "Fulfillment Systems", "slack_channel": "#fulfillment-systems"},
        {"id": "team-growth", "name": "Growth and Experience", "slack_channel": "#growth-experience"},
        {"id": "team-data", "name": "Data Platform", "slack_channel": "#data-platform"},
        {"id": "team-observability", "name": "Observability and Reliability", "slack_channel": "#observability-reliability"},
    ]

    technologies = [
        {"id": "tech-python", "name": "Python"},
        {"id": "tech-fastapi", "name": "FastAPI"},
        {"id": "tech-java", "name": "Java"},
        {"id": "tech-spring", "name": "Spring Boot"},
        {"id": "tech-node", "name": "Node.js"},
        {"id": "tech-postgres", "name": "PostgreSQL"},
        {"id": "tech-redis", "name": "Redis"},
        {"id": "tech-kafka", "name": "Kafka"},
        {"id": "tech-react", "name": "React"},
        {"id": "tech-elasticsearch", "name": "Elasticsearch"},
        {"id": "tech-clickhouse", "name": "ClickHouse"},
        {"id": "tech-opentelemetry", "name": "OpenTelemetry"},
    ]

    infrastructure = [
        {"id": "infra-k8s-east", "name": "k8s-prod-us-east", "category": "kubernetes-cluster", "region": "us-east-1"},
        {"id": "infra-k8s-west", "name": "k8s-prod-us-west", "category": "kubernetes-cluster", "region": "us-west-2"},
        {"id": "infra-redis-east", "name": "redis-prod-east", "category": "redis-cluster", "region": "us-east-1"},
        {"id": "infra-postgres-orders", "name": "postgres-orders-primary", "category": "postgres-cluster", "region": "us-east-1"},
        {"id": "infra-postgres-payments", "name": "postgres-payments-primary", "category": "postgres-cluster", "region": "us-east-1"},
        {"id": "infra-postgres-catalog", "name": "postgres-catalog-primary", "category": "postgres-cluster", "region": "us-west-2"},
        {"id": "infra-kafka", "name": "kafka-prod-cluster", "category": "kafka-cluster", "region": "us-east-1"},
        {"id": "infra-elastic", "name": "elastic-observability", "category": "search-cluster", "region": "us-east-1"},
        {"id": "infra-clickhouse", "name": "clickhouse-analytics", "category": "analytics-cluster", "region": "us-east-1"},
        {"id": "infra-worker-east", "name": "worker-pool-east", "category": "worker-pool", "region": "us-east-1"},
        {"id": "infra-worker-west", "name": "worker-pool-west", "category": "worker-pool", "region": "us-west-2"},
        {"id": "infra-gateway", "name": "edge-gateway-nodes", "category": "gateway", "region": "global"},
        {"id": "infra-cdn", "name": "global-cdn", "category": "cdn", "region": "global"},
        {"id": "infra-email", "name": "email-relay-egress", "category": "integration-egress", "region": "us-east-1"},
    ]

    databases = [
        {"id": "db-orders", "name": "orders-db", "engine": "postgres"},
        {"id": "db-payments", "name": "payments-db", "engine": "postgres"},
        {"id": "db-catalog", "name": "catalog-db", "engine": "postgres"},
        {"id": "db-user-profile", "name": "user-profile-db", "engine": "postgres"},
        {"id": "db-notifications", "name": "notifications-db", "engine": "postgres"},
        {"id": "db-fulfillment", "name": "fulfillment-db", "engine": "postgres"},
        {"id": "db-analytics", "name": "analytics-store", "engine": "clickhouse"},
        {"id": "db-observability", "name": "observability-store", "engine": "elasticsearch"},
        {"id": "db-checkout-cache", "name": "checkout-cache", "engine": "redis"},
        {"id": "db-session-cache", "name": "session-cache", "engine": "redis"},
    ]

    services = [
        ("svc-api-gateway", "API Gateway", "tier-0", "business-critical", "team-edge"),
        ("svc-web-bff", "Web BFF", "tier-0", "high", "team-growth"),
        ("svc-mobile-bff", "Mobile BFF", "tier-0", "high", "team-growth"),
        ("svc-auth", "Auth Service", "tier-1", "business-critical", "team-edge"),
        ("svc-user-profile", "User Profile Service", "tier-1", "high", "team-growth"),
        ("svc-catalog", "Catalog Service", "tier-1", "high", "team-commerce"),
        ("svc-search", "Search Service", "tier-1", "high", "team-commerce"),
        ("svc-pricing", "Pricing Service", "tier-1", "business-critical", "team-commerce"),
        ("svc-inventory", "Inventory Service", "tier-1", "business-critical", "team-fulfillment"),
        ("svc-cart", "Cart Service", "tier-1", "business-critical", "team-commerce"),
        ("svc-checkout", "Checkout Service", "tier-1", "business-critical", "team-commerce"),
        ("svc-order", "Order Service", "tier-1", "business-critical", "team-commerce"),
        ("svc-payment", "Payment Service", "tier-1", "business-critical", "team-payments"),
        ("svc-fraud", "Fraud Service", "tier-2", "high", "team-payments"),
        ("svc-ledger", "Ledger Service", "tier-2", "high", "team-payments"),
        ("svc-shipping", "Shipping Service", "tier-2", "high", "team-fulfillment"),
        ("svc-fulfillment", "Fulfillment Orchestrator", "tier-2", "high", "team-fulfillment"),
        ("svc-notification", "Notification Service", "tier-2", "medium", "team-growth"),
        ("svc-email", "Email Service", "tier-3", "medium", "team-growth"),
        ("svc-sms", "SMS Service", "tier-3", "medium", "team-growth"),
        ("svc-recommendation", "Recommendation Service", "tier-2", "medium", "team-growth"),
        ("svc-session", "Session Service", "tier-1", "high", "team-edge"),
        ("svc-feature-flag", "Feature Flag Service", "tier-2", "medium", "team-edge"),
        ("svc-event-ingest", "Event Ingestion Service", "tier-2", "medium", "team-data"),
        ("svc-event-router", "Event Router Service", "tier-2", "medium", "team-data"),
        ("svc-analytics-api", "Analytics API", "tier-2", "medium", "team-data"),
        ("svc-risk-score", "Risk Scoring Service", "tier-2", "medium", "team-payments"),
        ("svc-observability", "Observability API", "tier-2", "medium", "team-observability"),
        ("svc-alerting", "Alerting Service", "tier-2", "medium", "team-observability"),
        ("svc-incident-sync", "Incident Sync Service", "tier-3", "low", "team-observability"),
        ("svc-admin", "Admin Console Backend", "tier-2", "medium", "team-edge"),
        ("svc-billing-export", "Billing Export Service", "tier-3", "low", "team-data"),
    ]

    service_nodes = [
        {"id": service_id, "name": name, "tier": tier, "criticality": criticality, "domain": team_id.split("-", 1)[1]}
        for service_id, name, tier, criticality, team_id in services
    ]

    apis = [
        {"id": f"api-{service_id.removeprefix('svc-')}", "name": f"{name} API", "protocol": "https"}
        for service_id, name, *_ in services[:24]
    ]

    external_dependencies = [
        {"id": "ext-payment-provider", "name": "Northwind Payments Gateway", "category": "payment-provider"},
        {"id": "ext-email-provider", "name": "Postmark Relay", "category": "email-provider"},
        {"id": "ext-sms-provider", "name": "Twilio SMS", "category": "sms-provider"},
        {"id": "ext-fraud-feed", "name": "Consortium Fraud Feed", "category": "risk-data"},
    ]

    dependency_pairs = [
        ("svc-web-bff", "svc-api-gateway"), ("svc-mobile-bff", "svc-api-gateway"),
        ("svc-api-gateway", "svc-auth"), ("svc-api-gateway", "svc-session"), ("svc-api-gateway", "svc-feature-flag"),
        ("svc-api-gateway", "svc-catalog"), ("svc-api-gateway", "svc-search"), ("svc-api-gateway", "svc-cart"),
        ("svc-api-gateway", "svc-checkout"), ("svc-api-gateway", "svc-order"),
        ("svc-checkout", "svc-cart"), ("svc-checkout", "svc-pricing"), ("svc-checkout", "svc-inventory"), ("svc-checkout", "svc-payment"),
        ("svc-order", "svc-payment"), ("svc-order", "svc-inventory"), ("svc-order", "svc-fulfillment"), ("svc-order", "svc-notification"),
        ("svc-payment", "svc-fraud"), ("svc-payment", "svc-ledger"), ("svc-payment", "svc-risk-score"),
        ("svc-fraud", "svc-risk-score"), ("svc-fulfillment", "svc-shipping"), ("svc-notification", "svc-email"),
        ("svc-notification", "svc-sms"), ("svc-search", "svc-catalog"), ("svc-recommendation", "svc-catalog"),
        ("svc-recommendation", "svc-event-router"), ("svc-event-router", "svc-event-ingest"),
        ("svc-analytics-api", "svc-event-router"), ("svc-alerting", "svc-observability"),
        ("svc-incident-sync", "svc-alerting"), ("svc-admin", "svc-auth"), ("svc-admin", "svc-order"),
        ("svc-billing-export", "svc-ledger"), ("svc-billing-export", "svc-analytics-api"),
        ("svc-user-profile", "svc-auth"), ("svc-user-profile", "svc-session"),
        ("svc-cart", "svc-session"), ("svc-order", "svc-user-profile"),
    ]

    db_usage = [
        ("svc-auth", "db-user-profile"), ("svc-user-profile", "db-user-profile"),
        ("svc-catalog", "db-catalog"), ("svc-search", "db-catalog"),
        ("svc-pricing", "db-checkout-cache"), ("svc-cart", "db-session-cache"),
        ("svc-session", "db-session-cache"), ("svc-checkout", "db-orders"),
        ("svc-order", "db-orders"), ("svc-payment", "db-payments"),
        ("svc-ledger", "db-payments"), ("svc-fulfillment", "db-fulfillment"),
        ("svc-shipping", "db-fulfillment"), ("svc-notification", "db-notifications"),
        ("svc-analytics-api", "db-analytics"), ("svc-observability", "db-observability"),
    ]

    run_locations = [
        ("svc-api-gateway", "infra-gateway"), ("svc-web-bff", "infra-cdn"), ("svc-mobile-bff", "infra-cdn"),
        ("svc-auth", "infra-k8s-east"), ("svc-user-profile", "infra-k8s-east"), ("svc-catalog", "infra-k8s-west"),
        ("svc-search", "infra-k8s-west"), ("svc-pricing", "infra-k8s-east"), ("svc-inventory", "infra-k8s-east"),
        ("svc-cart", "infra-k8s-east"), ("svc-checkout", "infra-k8s-east"), ("svc-order", "infra-k8s-east"),
        ("svc-payment", "infra-k8s-east"), ("svc-fraud", "infra-worker-east"), ("svc-ledger", "infra-worker-east"),
        ("svc-shipping", "infra-worker-west"), ("svc-fulfillment", "infra-worker-east"), ("svc-notification", "infra-worker-east"),
        ("svc-email", "infra-email"), ("svc-sms", "infra-worker-east"), ("svc-recommendation", "infra-worker-west"),
        ("svc-session", "infra-k8s-east"), ("svc-feature-flag", "infra-k8s-east"), ("svc-event-ingest", "infra-kafka"),
        ("svc-event-router", "infra-kafka"), ("svc-analytics-api", "infra-clickhouse"), ("svc-risk-score", "infra-worker-east"),
        ("svc-observability", "infra-elastic"), ("svc-alerting", "infra-elastic"), ("svc-incident-sync", "infra-worker-east"),
        ("svc-admin", "infra-k8s-east"), ("svc-billing-export", "infra-clickhouse"),
    ]

    db_hosts = [
        ("db-orders", "infra-postgres-orders"),
        ("db-payments", "infra-postgres-payments"),
        ("db-catalog", "infra-postgres-catalog"),
        ("db-user-profile", "infra-postgres-orders"),
        ("db-notifications", "infra-postgres-orders"),
        ("db-fulfillment", "infra-postgres-orders"),
        ("db-analytics", "infra-clickhouse"),
        ("db-observability", "infra-elastic"),
        ("db-checkout-cache", "infra-redis-east"),
        ("db-session-cache", "infra-redis-east"),
    ]

    service_technologies = [
        ("svc-api-gateway", "tech-node"), ("svc-web-bff", "tech-react"), ("svc-mobile-bff", "tech-react"),
        ("svc-auth", "tech-java"), ("svc-auth", "tech-spring"), ("svc-user-profile", "tech-python"), ("svc-user-profile", "tech-fastapi"),
        ("svc-catalog", "tech-java"), ("svc-search", "tech-elasticsearch"), ("svc-pricing", "tech-python"),
        ("svc-pricing", "tech-redis"), ("svc-inventory", "tech-java"), ("svc-cart", "tech-redis"),
        ("svc-checkout", "tech-java"), ("svc-order", "tech-java"), ("svc-payment", "tech-java"),
        ("svc-payment", "tech-postgres"), ("svc-fraud", "tech-python"), ("svc-ledger", "tech-postgres"),
        ("svc-fulfillment", "tech-kafka"), ("svc-notification", "tech-kafka"), ("svc-email", "tech-node"),
        ("svc-sms", "tech-node"), ("svc-event-ingest", "tech-kafka"), ("svc-event-router", "tech-kafka"),
        ("svc-analytics-api", "tech-clickhouse"), ("svc-observability", "tech-opentelemetry"),
    ]

    team_ownership = [(service_id, team_id) for service_id, _, _, _, team_id in services]
    exposes_api = [(service_id, f"api-{service_id.removeprefix('svc-')}") for service_id, *_ in services[:24]]
    calls_api = [
        ("svc-api-gateway", "api-auth"), ("svc-api-gateway", "api-session"), ("svc-api-gateway", "api-catalog"),
        ("svc-api-gateway", "api-checkout"), ("svc-api-gateway", "api-order"), ("svc-api-gateway", "api-search"),
        ("svc-checkout", "api-payment"), ("svc-order", "api-payment"), ("svc-order", "api-fulfillment"),
        ("svc-notification", "api-email"), ("svc-notification", "api-sms"), ("svc-search", "api-catalog"),
    ]

    deployments = []
    for index, (service_id, name, *_rest) in enumerate(services * 2, start=1):
        deployed_at = base_time + timedelta(hours=index * 18)
        deployments.append(
            {
                "id": f"dep-{index:03d}",
                "version": f"2026.08.{(index % 28) + 1}",
                "deployed_at": deployed_at.isoformat(),
                "change_summary": f"Deterministic rollout for {name}.",
                "service_id": service_id,
            }
        )

    scenarios = [
        ("Redis degradation", "checkout-cache saturation increases payment latency", "critical", "active", "svc-payment", "dep-026"),
        ("PostgreSQL connection exhaustion", "orders database pool is exhausted", "high", "monitoring", "svc-order", None),
        ("Bad deployment", "new payment validation path rejects valid cards", "critical", "resolved", "svc-payment", "dep-045"),
        ("Kafka consumer lag", "event router backlog delays notifications", "high", "active", "svc-event-router", None),
        ("External payment provider outage", "third-party payment gateway timeouts", "critical", "monitoring", "svc-payment", None),
        ("Infrastructure failure", "us-east worker pool node failure impacts async jobs", "high", "resolved", "svc-fulfillment", None),
        ("API timeout cascade", "inventory timeout increases checkout latency", "critical", "active", "svc-inventory", None),
    ]

    incidents = []
    involved_relationships = []
    caused_by_relationships = []
    related_incidents = []
    affected_relationships = []

    for index in range(56):
        scenario_name, summary, severity, status, primary_service, caused_by = scenarios[index % len(scenarios)]
        started_at = base_time + timedelta(hours=36 + index * 9)
        incident_id = f"inc-{index + 1:03d}"
        incidents.append(
            {
                "id": incident_id,
                "title": f"{scenario_name} #{index + 1}",
                "severity": severity if index < 16 else ["critical", "high", "medium", "low"][index % 4],
                "status": status if index < 20 else ["active", "monitoring", "resolved"][index % 3],
                "started_at": started_at.isoformat(),
                "scenario": scenario_name,
                "summary": f"Synthetic scenario: {summary}.",
            }
        )
        affected_relationships.append((incident_id, primary_service))
        involved_relationships.extend(
            [
                (incident_id, primary_service),
                (incident_id, "svc-checkout" if primary_service != "svc-checkout" else "svc-order"),
            ]
        )
        if caused_by:
            caused_by_relationships.append((incident_id, caused_by))
        if index > 0:
            related_incidents.append((incident_id, f"inc-{index:03d}"))

    return {
        "Team": teams,
        "Technology": technologies,
        "Infrastructure": infrastructure,
        "Database": databases,
        "Service": service_nodes,
        "API": apis,
        "ExternalDependency": external_dependencies,
        "REL_OWNED_BY": [{"source_id": source, "target_id": target, "properties": {}} for source, target in team_ownership],
        "REL_DEPENDS_ON": [{"source_id": source, "target_id": target, "properties": {}} for source, target in dependency_pairs],
        "REL_USES": [{"source_id": source, "target_id": target, "properties": {}} for source, target in db_usage],
        "REL_RUNS_ON": [{"source_id": source, "target_id": target, "properties": {}} for source, target in run_locations],
        "REL_HOSTED_ON": [{"source_id": source, "target_id": target, "properties": {}} for source, target in db_hosts],
        "REL_USES_TECHNOLOGY": [{"source_id": source, "target_id": target, "properties": {}} for source, target in service_technologies],
        "REL_EXPOSES": [{"source_id": source, "target_id": target, "properties": {}} for source, target in exposes_api],
        "REL_CALLS": [{"source_id": source, "target_id": target, "properties": {}} for source, target in calls_api],
        "Deployment": [{k: v for k, v in dep.items() if k != "service_id"} for dep in deployments],
        "REL_DEPLOYED_TO": [
            {"source_id": dep["id"], "target_id": dep["service_id"], "properties": {}}
            for dep in deployments
        ],
        "Incident": incidents,
        "REL_AFFECTED": [{"source_id": source, "target_id": target, "properties": {}} for source, target in affected_relationships],
        "REL_INVOLVED": [{"source_id": source, "target_id": target, "properties": {}} for source, target in involved_relationships],
        "REL_CAUSED_BY": [{"source_id": source, "target_id": target, "properties": {}} for source, target in caused_by_relationships],
        "REL_RELATED_TO": [{"source_id": source, "target_id": target, "properties": {}} for source, target in related_incidents],
        "REL_PROVIDES": [
            {"source_id": "ext-payment-provider", "target_id": "api-payment", "properties": {}},
            {"source_id": "ext-email-provider", "target_id": "api-email", "properties": {}},
            {"source_id": "ext-sms-provider", "target_id": "api-sms", "properties": {}},
            {"source_id": "ext-fraud-feed", "target_id": "api-risk-score", "properties": {}},
        ],
    }


def upsert_label(db: Neo4jDatabase, label: str, rows: list[dict]) -> None:
    query = UPSERT_NODE_QUERY.replace("%LABEL%", label)
    db.execute_write(query, {"rows": rows})


def upsert_relationship(db: Neo4jDatabase, relationship_type: str, rows: list[dict]) -> None:
    query = UPSERT_RELATIONSHIP_QUERY.replace("%REL_TYPE%", relationship_type)
    db.execute_write(query, {"rows": rows})


def main() -> int:
    try:
        settings = get_settings()
        db = Neo4jDatabase(settings)
        db.verify()
        dataset = build_dataset()

        for label in ["Team", "Technology", "Infrastructure", "Database", "Service", "API", "ExternalDependency", "Deployment", "Incident"]:
            upsert_label(db, label, dataset[label])

        for rel_key in [
            "REL_OWNED_BY", "REL_DEPENDS_ON", "REL_USES", "REL_RUNS_ON", "REL_HOSTED_ON",
            "REL_USES_TECHNOLOGY", "REL_EXPOSES", "REL_CALLS", "REL_DEPLOYED_TO", "REL_AFFECTED",
            "REL_INVOLVED", "REL_CAUSED_BY", "REL_RELATED_TO", "REL_PROVIDES",
        ]:
            upsert_relationship(db, rel_key.removeprefix("REL_"), dataset[rel_key])

        counts = db.execute_read(COUNT_QUERY)
        relationship_count = db.execute_read(REL_COUNT_QUERY)[0]["count"]
        db.close()

        print("Seed complete.\n")
        for row in counts:
            print(f"{row['label']}s: {row['count']}")
        print(f"Relationships: {relationship_count}")
        return 0
    except (ConfigError, DatabaseConnectionError) as exc:
        print(f"Seed failed: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
