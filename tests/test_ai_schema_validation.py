import pytest
from pydantic import ValidationError

from app.schemas.ai import (
    GeminiRawRecommendation,
    GeminiRawResponse,
    InventoryAnalysisResponse,
)


def valid_recommendation():
    return {
        "sku": "TEST-001",
        "explanation": "Reposición recomendada.",
        "priority": "HIGH",
        "suggested_quantity": 10,
    }


@pytest.mark.parametrize(
    "field,value",
    [
        ("sku", ""),
        ("sku", "A" * 51),
        ("explanation", ""),
        ("explanation", "A" * 1001),
        ("suggested_quantity", -1),
        ("priority", "INVALID"),
    ],
)
def test_rejects_invalid_recommendation(field, value):
    data = valid_recommendation()
    data[field] = value

    with pytest.raises(ValidationError):
        GeminiRawRecommendation.model_validate(data)


@pytest.mark.parametrize(
    "summary",
    ["", "A" * 2001],
)
def test_rejects_invalid_summary(summary):
    with pytest.raises(ValidationError):
        GeminiRawResponse.model_validate(
            {
                "summary": summary,
                "recommendations": [],
            }
        )


@pytest.mark.parametrize(
    "missing_field",
    ["summary", "recommendations"],
)
def test_rejects_missing_response_fields(missing_field):
    data = {
        "summary": "Resumen válido.",
        "recommendations": [],
    }

    del data[missing_field]

    with pytest.raises(ValidationError):
        GeminiRawResponse.model_validate(data)


def test_accepts_maximum_valid_lengths():
    data = {
        "summary": "A" * 2000,
        "recommendations": [
            {
                "sku": "A" * 50,
                "explanation": "A" * 1000,
                "priority": "HIGH",
                "suggested_quantity": 10,
            }
        ],
    }

    result = GeminiRawResponse.model_validate(data)

    assert len(result.summary) == 2000
    assert len(result.recommendations[0].sku) == 50
    assert len(result.recommendations[0].explanation) == 1000


@pytest.mark.parametrize("source", ["gemini", "fallback"])
def test_accepts_valid_analysis_source(source):
    result = InventoryAnalysisResponse(
        source=source,
        summary="Resumen válido.",
        total_critical_products=0,
        recommendations=[],
    )

    assert result.source == source


def test_rejects_invalid_analysis_source():
    with pytest.raises(ValidationError):
        InventoryAnalysisResponse(
            source="unknown",
            summary="Resumen válido.",
            total_critical_products=0,
            recommendations=[],
        )