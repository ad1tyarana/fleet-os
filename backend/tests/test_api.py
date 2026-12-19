"""Integration tests for FleetOS FastAPI REST endpoints."""

from fastapi.testclient import TestClient
from app.main import app


def test_root_status():
    with TestClient(app) as client:
        res = client.get("/")
        assert res.status_code == 200
        assert res.json()["status"] == "Backend Running"


def test_vehicles_list_and_filters():
    with TestClient(app) as client:
        res = client.get("/vehicles")
        assert res.status_code == 200
        vehicles = res.json()
        assert len(vehicles) == 50

        filtered = client.get("/vehicles", params={"search": "V001"})
        assert filtered.status_code == 200
        assert any(v["vehicle_id"] == "V001" for v in filtered.json())


def test_single_vehicle_found_and_404():
    with TestClient(app) as client:
        assert client.get("/vehicles/V001").status_code == 200
        assert client.get("/vehicles/V999").status_code == 404


def test_health_and_events():
    with TestClient(app) as client:
        health = client.get("/health").json()
        assert health["total_vehicles"] == 50
        assert health["healthy"] + health["warning"] + health["critical"] == 50
        assert client.get("/events").status_code == 200
        assert client.get("/events/active").status_code == 200


def test_analytics_endpoints():
    with TestClient(app) as client:
        ov = client.get("/analytics/overview")
        assert ov.status_code == 200
        assert ov.json()["vehicles"] == 50
        assert client.get("/analytics/dashboard").status_code == 200
