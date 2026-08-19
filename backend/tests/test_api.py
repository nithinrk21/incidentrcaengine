from __future__ import annotations


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_incident(client):
    response = client.get("/api/incidents/inc-redis-001")
    assert response.status_code == 200
    assert response.json()["id"] == "inc-redis-001"


def test_invalid_incident_returns_404(client):
    response = client.get("/api/incidents/does-not-exist")
    assert response.status_code == 404


def test_dependency_traversal(client):
    response = client.get("/api/services/svc-payment/dependencies")
    assert response.status_code == 200
    body = response.json()
    assert body[0]["hop_count"] == 2
    assert body[0]["path"][0] == "Payment Service"


def test_blast_radius(client):
    response = client.get("/api/services/svc-payment/blast-radius")
    assert response.status_code == 200
    body = response.json()
    assert body[0]["hop_count"] == 1
    assert body[0]["service"]["id"] == "svc-checkout"


def test_empty_graph_results_for_unknown_service(client):
    response = client.get("/api/services/unknown/incidents")
    assert response.status_code == 404
