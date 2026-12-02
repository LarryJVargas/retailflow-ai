
from datetime import date
from unittest.mock import patch

import pytest
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.models.ai_usage import AIUsage
from app.services.ai_budget_service import (
    get_current_usage_date,
    reserve_ai_request,
)


@pytest.fixture
def demo_budget(monkeypatch):
    settings = get_settings()

    monkeypatch.setattr(settings, "demo_mode", True)
    monkeypatch.setattr(settings, "demo_ai_daily_limit", 2)
    monkeypatch.setattr(settings, "gemini_api_key", "fake-test-key")

    return settings


@pytest.fixture
def critical_product(client):
    response = client.post(
        "/products",
        json={
            "name": "Budget Test Product",
            "sku": "BUDGET-001",
            "category": "Test",
            "price": 10.0,
            "stock": 0,
            "minimum_stock": 5,
        },
    )

    assert response.status_code == 201
    return response.json()


def test_first_request_creates_counter(
    db_session, demo_budget
):
    assert reserve_ai_request(db_session) is True

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage is not None
    assert usage.request_count == 1


def test_request_increments_counter(
    db_session, demo_budget
):
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is True

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage.request_count == 2


def test_budget_rejects_request_above_limit(
    db_session, demo_budget
):
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is False

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage.request_count == 2


def test_zero_budget_disables_gemini(
    db_session, demo_budget, monkeypatch
):
    monkeypatch.setattr(
        demo_budget, "demo_ai_daily_limit", 0
    )

    assert reserve_ai_request(db_session) is False
    assert db_session.scalars(
        select(AIUsage)
    ).all() == []


def test_normal_mode_does_not_consume_budget(
    db_session, demo_budget, monkeypatch
):
    monkeypatch.setattr(demo_budget, "demo_mode", False)

    for _ in range(5):
        assert reserve_ai_request(db_session) is True

    assert db_session.scalars(
        select(AIUsage)
    ).all() == []


def test_new_day_has_new_budget(
    db_session, demo_budget, monkeypatch
):
    from app.services import ai_budget_service

    first_day = date(2026, 11, 30)
    next_day = date(2026, 12, 1)

    monkeypatch.setattr(
        ai_budget_service,
        "get_current_usage_date",
        lambda: first_day,
    )

    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is False

    monkeypatch.setattr(
        ai_budget_service,
        "get_current_usage_date",
        lambda: next_day,
    )

    assert reserve_ai_request(db_session) is True

    assert db_session.get(
        AIUsage, first_day
    ).request_count == 2

    assert db_session.get(
        AIUsage, next_day
    ).request_count == 1


def test_budget_persists_across_sessions(
    db_session, demo_budget
):
    from sqlalchemy.orm import Session

    assert reserve_ai_request(db_session) is True

    with Session(bind=db_session.get_bind()) as other_session:
        assert reserve_ai_request(other_session) is True
        assert reserve_ai_request(other_session) is False

        usage = other_session.get(
            AIUsage, get_current_usage_date()
        )

        assert usage.request_count == 2


def test_database_error_denies_reservation(
    db_session, demo_budget
):
    with patch.object(
        db_session,
        "execute",
        side_effect=SQLAlchemyError("Database unavailable"),
    ):
        assert reserve_ai_request(db_session) is False


def test_healthy_inventory_does_not_consume_budget(
    client, db_session, demo_budget
):
    with patch("google.genai.Client") as mock_client:
        response = client.post("/ai/analyze-inventory")

    assert response.status_code == 200
    assert response.json()["total_critical_products"] == 0

    mock_client.assert_not_called()

    assert db_session.scalars(
        select(AIUsage)
    ).all() == []


def test_missing_api_key_does_not_consume_budget(
    client,
    db_session,
    demo_budget,
    critical_product,
    monkeypatch,
):
    monkeypatch.setattr(
        demo_budget, "gemini_api_key", ""
    )

    with patch("google.genai.Client") as mock_client:
        response = client.post("/ai/analyze-inventory")

    assert response.status_code == 200
    assert response.json()["source"] == "fallback"

    mock_client.assert_not_called()

    assert db_session.scalars(
        select(AIUsage)
    ).all() == []


def test_exhausted_budget_uses_fallback(
    client,
    db_session,
    demo_budget,
    critical_product,
):
    assert reserve_ai_request(db_session) is True
    assert reserve_ai_request(db_session) is True

    with patch("google.genai.Client") as mock_client:
        response = client.post("/ai/analyze-inventory")

        mock_client.return_value.models.generate_content \
            .assert_not_called()

    assert response.status_code == 200
    assert response.json()["source"] == "fallback"
    assert response.json()["total_critical_products"] == 1

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage.request_count == 2


def test_failed_gemini_attempt_consumes_budget(
    client,
    db_session,
    demo_budget,
    critical_product,
):
    with patch("google.genai.Client") as mock_client:
        generate = mock_client.return_value.models.generate_content
        generate.side_effect = TimeoutError("API timeout")

        response = client.post("/ai/analyze-inventory")

        generate.assert_called_once()

    assert response.status_code == 200
    assert response.json()["source"] == "fallback"

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage.request_count == 1


def test_valid_gemini_response_consumes_budget(
    client,
    db_session,
    demo_budget,
    critical_product,
):
    import json

    payload = {
        "summary": "Inventory requires replenishment.",
        "recommendations": [
            {
                "sku": "BUDGET-001",
                "explanation": "Product is out of stock.",
                "priority": "CRITICAL",
                "suggested_quantity": 5,
            }
        ],
    }

    with patch("google.genai.Client") as mock_client:
        generate = mock_client.return_value.models.generate_content
        generate.return_value.text = json.dumps(payload)

        response = client.post("/ai/analyze-inventory")

        generate.assert_called_once()

    assert response.status_code == 200
    assert response.json()["source"] == "gemini"

    usage = db_session.get(
        AIUsage, get_current_usage_date()
    )

    assert usage.request_count == 1
