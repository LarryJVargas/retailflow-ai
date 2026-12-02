
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import get_settings
from app.data.seed_products import SAMPLE_PRODUCTS
from app.models.product import Product


@pytest.fixture
def demo_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "demo_mode", True)
    monkeypatch.setattr(settings, "demo_max_products", 50)


@pytest.fixture
def protected_product(db_session: Session) -> Product:
    product = Product(**SAMPLE_PRODUCTS[0])
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def sample_payload() -> dict:
    return {
        "name": "Demo Test Product",
        "sku": "DEMO-TEST-001",
        "category": "Test",
        "price": 10.0,
        "stock": 5,
        "minimum_stock": 1,
    }


def test_demo_can_read_protected_product(
    client, demo_enabled, protected_product
):
    response = client.get(f"/products/{protected_product.id}")
    assert response.status_code == 200


def test_demo_cannot_update_protected_product(
    client, demo_enabled, protected_product
):
    original_stock = protected_product.stock

    response = client.patch(
        f"/products/{protected_product.id}",
        json={"stock": 999},
    )

    assert response.status_code == 403

    current = client.get(
        f"/products/{protected_product.id}"
    ).json()

    assert current["stock"] == original_stock


def test_demo_cannot_delete_protected_product(
    client, demo_enabled, protected_product
):
    response = client.delete(
        f"/products/{protected_product.id}"
    )

    assert response.status_code == 403
    assert client.get(
        f"/products/{protected_product.id}"
    ).status_code == 200


def test_demo_cannot_create_reserved_sku(
    client, demo_enabled, sample_payload
):
    sample_payload["sku"] = SAMPLE_PRODUCTS[0]["sku"]

    response = client.post(
        "/products", json=sample_payload
    )

    assert response.status_code == 409


def test_demo_can_create_test_product(
    client, demo_enabled, sample_payload
):
    response = client.post(
        "/products", json=sample_payload
    )

    assert response.status_code == 201


def test_demo_can_update_test_product(
    client, demo_enabled, sample_payload
):
    created = client.post(
        "/products", json=sample_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"stock": 20},
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 20


def test_demo_can_delete_test_product(
    client, demo_enabled, sample_payload
):
    created = client.post(
        "/products", json=sample_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 204
    assert client.get(
        f"/products/{product_id}"
    ).status_code == 404


def test_demo_cannot_assign_reserved_sku(
    client, demo_enabled, sample_payload
):
    created = client.post(
        "/products", json=sample_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"sku": SAMPLE_PRODUCTS[0]["sku"]},
    )

    assert response.status_code == 409


def test_demo_catalog_capacity(
    client,
    demo_enabled,
    db_session,
    sample_payload,
    monkeypatch,
):
    monkeypatch.setattr(
        get_settings(), "demo_max_products", 14
    )

    # Insert 13 products directly into the test database.
    for i in range(13):
        db_session.add(
            Product(
                **{
                    **sample_payload,
                    "sku": f"CAPACITY-{i:03d}",
                }
            )
        )

    db_session.commit()

    # The fourteenth product must be accepted.
    response = client.post(
        "/products", json=sample_payload
    )
    assert response.status_code == 201

    # The fifteenth product must be rejected.
    response = client.post(
        "/products",
        json={
            **sample_payload,
            "sku": "CAPACITY-OVERFLOW",
        },
    )
    assert response.status_code == 409
    assert len(client.get("/products").json()) == 14


def test_normal_mode_can_modify_protected_product(
    client, protected_product, monkeypatch
):
    monkeypatch.setattr(
        get_settings(), "demo_mode", False
    )

    response = client.patch(
        f"/products/{protected_product.id}",
        json={"stock": 99},
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 99


def test_normal_mode_can_delete_protected_product(
    client, protected_product, monkeypatch
):
    monkeypatch.setattr(
        get_settings(), "demo_mode", False
    )

    response = client.delete(
        f"/products/{protected_product.id}"
    )

    assert response.status_code == 204


@pytest.mark.parametrize(
    "field",
    [
        "name",
        "sku",
        "category",
        "price",
        "stock",
        "minimum_stock",
    ],
)
def test_patch_rejects_explicit_null(
    client, sample_payload, field
):
    created = client.post(
        "/products", json=sample_payload
    )
    assert created.status_code == 201

    product_id = created.json()["id"]

    response = client.patch(
        f"/products/{product_id}",
        json={field: None},
    )

    assert response.status_code == 422
