
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def valid_payload() -> dict:
    return {
        "name": "Boundary Test Product",
        "sku": "BOUNDARY-001",
        "category": "Test",
        "price": 100.0,
        "stock": 10,
        "minimum_stock": 5,
    }


@pytest.mark.parametrize(
    "field,maximum,overflow",
    [
        ("price", 999_999_999.99, 1_000_000_000),
        ("stock", 1_000_000, 1_000_001),
        ("minimum_stock", 1_000_000, 1_000_001),
    ],
)
def test_create_accepts_maximum_value(
    client: TestClient,
    valid_payload,
    field,
    maximum,
    overflow,
):
    valid_payload[field] = maximum

    response = client.post(
        "/products", json=valid_payload
    )

    assert response.status_code == 201
    assert response.json()[field] == maximum


@pytest.mark.parametrize(
    "field,value",
    [
        ("price", 1_000_000_000),
        ("stock", 1_000_001),
        ("minimum_stock", 1_000_001),
    ],
)
def test_create_rejects_above_maximum(
    client: TestClient,
    valid_payload,
    field,
    value,
):
    valid_payload[field] = value

    response = client.post(
        "/products", json=valid_payload
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field,value",
    [
        ("price", 999_999_999.99),
        ("stock", 1_000_000),
        ("minimum_stock", 1_000_000),
    ],
)
def test_patch_accepts_maximum_value(
    client: TestClient,
    valid_payload,
    field,
    value,
):
    created = client.post(
        "/products", json=valid_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={field: value},
    )

    assert response.status_code == 200
    assert response.json()[field] == value


@pytest.mark.parametrize(
    "field,value",
    [
        ("price", 1_000_000_000),
        ("stock", 1_000_001),
        ("minimum_stock", 1_000_001),
    ],
)
def test_patch_rejects_above_maximum(
    client: TestClient,
    valid_payload,
    field,
    value,
):
    created = client.post(
        "/products", json=valid_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={field: value},
    )

    assert response.status_code == 422

    current = client.get(
        f"/products/{product_id}"
    )

    assert current.status_code == 200
    assert current.json()[field] == valid_payload[field]


@pytest.mark.parametrize(
    "value",
    ["NaN", "Infinity", "-Infinity"],
)
def test_create_rejects_non_finite_price(
    client: TestClient,
    valid_payload,
    value,
):
    valid_payload["price"] = value

    response = client.post(
        "/products", json=valid_payload
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "value",
    ["NaN", "Infinity", "-Infinity"],
)
def test_patch_rejects_non_finite_price(
    client: TestClient,
    valid_payload,
    value,
):
    created = client.post(
        "/products", json=valid_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"price": value},
    )

    assert response.status_code == 422
