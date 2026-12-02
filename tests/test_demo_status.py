
import pytest
from sqlalchemy import select

from app.config import get_settings
from app.data.seed_products import PROTECTED_SKUS
from app.models.ai_usage import AIUsage
from app.services.ai_budget_service import reserve_ai_request


@pytest.fixture
def demo_settings(monkeypatch):
    settings = get_settings()

    monkeypatch.setattr(settings, "demo_mode", True)
    monkeypatch.setattr(settings, "demo_max_products", 50)
    monkeypatch.setattr(settings, "demo_ai_daily_limit", 10)

    return settings


def test_demo_status_when_disabled(client, monkeypatch):
    monkeypatch.setattr(
        get_settings(), "demo_mode", False
    )

    response = client.get("/demo/status")

    assert response.status_code == 200

    assert response.json() == {
        "demo_mode": False,
        "catalog": None,
        "ai": None,
    }


def test_demo_status_when_enabled(client, demo_settings):
    response = client.get("/demo/status")

    assert response.status_code == 200

    data = response.json()

    assert data["demo_mode"] is True
    assert data["catalog"]["max_products"] == 50
    assert data["catalog"]["current_products"] == 0
    assert data["ai"]["daily_limit"] == 10
    assert data["ai"]["used_today"] == 0
    assert data["ai"]["remaining_today"] == 10
    assert data["ai"]["reset_timezone"] == "UTC"


def test_demo_status_exposes_protected_skus(
    client, demo_settings
):
    response = client.get("/demo/status")

    assert response.status_code == 200

    protected = response.json()["catalog"]["protected_skus"]

    assert len(protected) == 14
    assert protected == sorted(PROTECTED_SKUS)


def test_demo_status_reflects_catalog_changes(
    client, demo_settings
):
    response = client.post(
        "/products",
        json={
            "name": "Demo Status Test Product",
            "sku": "STATUS-001",
            "category": "Test",
            "price": 10.0,
            "stock": 5,
            "minimum_stock": 2,
        },
    )

    assert response.status_code == 201

    product_id = response.json()["id"]

    response = client.get("/demo/status")

    assert response.json()["catalog"]["current_products"] == 1

    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 204

    response = client.get("/demo/status")

    assert response.json()["catalog"]["current_products"] == 0


def test_demo_status_reflects_ai_usage(
    client, db_session, demo_settings
):
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is True

    response = client.get("/demo/status")

    assert response.status_code == 200

    ai = response.json()["ai"]

    assert ai["daily_limit"] == 10
    assert ai["used_today"] == 2
    assert ai["remaining_today"] == 8


def test_demo_status_when_budget_exhausted(
    client, db_session, demo_settings
):
    for _ in range(10):
        assert reserve_ai_request(db_session) is True

    assert reserve_ai_request(db_session) is False

    response = client.get("/demo/status")

    ai = response.json()["ai"]

    assert ai["used_today"] == 10
    assert ai["remaining_today"] == 0


def test_demo_status_handles_reduced_limit(
    client, db_session, demo_settings, monkeypatch
):
    for _ in range(3):
        assert reserve_ai_request(db_session) is True

    monkeypatch.setattr(
        demo_settings, "demo_ai_daily_limit", 2
    )

    response = client.get("/demo/status")

    ai = response.json()["ai"]

    assert ai["daily_limit"] == 2
    assert ai["used_today"] == 3
    assert ai["remaining_today"] == 0


def test_demo_status_does_not_consume_budget(
    client, db_session, demo_settings
):
    for _ in range(5):
        response = client.get("/demo/status")
        assert response.status_code == 200

    assert db_session.scalars(
        select(AIUsage)
    ).all() == []


def test_demo_status_disables_response_caching(
    client, demo_settings
):
    response = client.get("/demo/status")

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
