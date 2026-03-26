import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_bcm.db"
os.environ["JWT_SECRET_KEY"] = "test-secret"

from fastapi.testclient import TestClient

from backend.database import Base, engine
from backend.main import app

client = TestClient(app)


def auth_headers() -> dict[str, str]:
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_bcm.db")
    if db_file.exists():
        db_file.unlink()


def test_asset_bia_plan_flow() -> None:
    headers = auth_headers()

    asset = client.post(
        "/assets",
        headers=headers,
        json={
            "name": "Payments API",
            "type": "service",
            "criticality_tier": "tier_1",
            "owner": "Ops Team",
            "rto_hours": 4,
            "rpo_hours": 1,
            "status": "active",
        },
    )
    assert asset.status_code == 200
    asset_id = asset.json()["id"]

    bia = client.post(
        "/bia",
        headers=headers,
        json={
            "asset_id": asset_id,
            "scenario": "Regional outage",
            "financial_impact": 40,
            "operational_impact": 30,
            "reputational_impact": 10,
        },
    )
    assert bia.status_code == 200
    assert bia.json()["disruption_level"] in {"high", "critical"}

    plan = client.post(
        "/plans",
        headers=headers,
        json={
            "asset_id": asset_id,
            "status": "approved",
            "steps_json": [
                {"title": "Activate response", "details": "Start incident bridge"},
                {"title": "Failover", "details": "Switch to secondary region"},
            ],
        },
    )
    assert plan.status_code == 200

    pdf = client.get(f"/plans/{asset_id}/pdf", headers=headers)
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"


def test_dashboard_endpoint() -> None:
    headers = auth_headers()
    response = client.get("/dashboard", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert "assets_total" in body
    assert "plan_coverage_percent" in body
