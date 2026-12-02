"""Tests de rate limiting para los endpoints protegidos con SlowAPI.

Estrategia de aislamiento:
  Cada test usa el fixture `limiter_reset` que vacía el almacenamiento en
  memoria del limiter antes de cada función, garantizando que los contadores
  no se acumulen entre tests ni interfieran con la suite existente.

  Los límites se sobreescriben temporalmente a valores muy bajos (ej. "2/minute")
  para evitar que los tests necesiten hacer decenas de peticiones para disparar
  el 429.

Nota sobre mocking de límites:
  SlowAPI evalúa los límites en tiempo de despacho. Sobrescribimos
  settings.rate_limit_* temporalmente usando monkeypatch de pytest,
  y forzamos la recarga del limiter con `app.state.limiter.reset()`.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def limiter_reset(client: TestClient) -> None:
    """Vacía el almacenamiento en memoria del limiter antes de cada test."""
    from app.main import app
    app.state.limiter.reset()


# ---------------------------------------------------------------------------
# Tests de rate limiting en POST /products
# ---------------------------------------------------------------------------

def test_create_product_rate_limit_allows_requests_within_limit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que las peticiones dentro del límite respondan con 201."""
    from app.config import get_settings
    monkeypatch.setattr(get_settings(), "rate_limit_write", "5/minute")

    payload = {
        "name": "Producto Rate Test",
        "sku": "RATE-001",
        "category": "Test",
        "price": 10.0,
        "stock": 5,
        "minimum_stock": 1,
    }
    response = client.post("/products", json=payload)
    assert response.status_code == 201


def test_create_product_rate_limit_returns_429_when_exceeded(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que se devuelva HTTP 429 al superar el límite de creación de productos."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(get_settings(), "rate_limit_write", "2/minute")
    app.state.limiter.reset()

    base_payload = {
        "name": "Rate Limit Product",
        "sku": "RATE-TMP",
        "category": "Test",
        "price": 5.0,
        "stock": 1,
        "minimum_stock": 0,
    }

    statuses = []
    for i in range(4):
        payload = {**base_payload, "sku": f"RATE-TMP-{i}"}
        response = client.post("/products", json=payload)
        statuses.append(response.status_code)

    # Las primeras 2 peticiones deben pasar; a partir de la 3era debe recibirse 429
    assert statuses[0] in (201, 409)
    assert statuses[1] in (201, 409)
    assert 429 in statuses, f"Se esperaba al menos un 429, se obtuvo: {statuses}"


def test_delete_product_rate_limit_returns_429_when_exceeded(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que DELETE /products responde 429 al superar el límite."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(get_settings(), "rate_limit_delete", "1/minute")
    app.state.limiter.reset()

    # Crear dos productos para intentar eliminar
    for i in range(2):
        client.post(
            "/products",
            json={
                "name": f"Producto Del {i}",
                "sku": f"DEL-RATE-{i:03d}",
                "category": "Test",
                "price": 1.0,
                "stock": 1,
                "minimum_stock": 0,
            },
        )

    # Listar para obtener IDs reales
    products = client.get("/products").json()
    assert len(products) >= 2

    id1 = products[0]["id"]
    id2 = products[1]["id"]

    r1 = client.delete(f"/products/{id1}")
    r2 = client.delete(f"/products/{id2}")

    # La segunda petición debe ser rechazada por rate limit (límite: 1/minute)
    assert r1.status_code == 204
    assert r2.status_code == 429


# ---------------------------------------------------------------------------
# Tests de rate limiting en POST /ai/analyze-inventory
# ---------------------------------------------------------------------------

def test_ai_rate_limit_allows_requests_within_limit(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que las peticiones dentro del límite de IA respondan con 200."""
    from app.config import get_settings
    monkeypatch.setattr(get_settings(), "rate_limit_ai", "5/minute")

    response = client.post("/ai/analyze-inventory")
    assert response.status_code == 200


def test_ai_rate_limit_returns_429_when_exceeded(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que POST /ai/analyze-inventory devuelve 429 al superar el límite."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(get_settings(), "rate_limit_ai", "2/minute")
    app.state.limiter.reset()

    statuses = [client.post("/ai/analyze-inventory").status_code for _ in range(4)]

    assert statuses[0] == 200
    assert statuses[1] == 200
    assert 429 in statuses, f"Se esperaba al menos un 429, se obtuvo: {statuses}"


# ---------------------------------------------------------------------------
# Test de estructura de respuesta 429
# ---------------------------------------------------------------------------


def test_rate_limit_response_structure(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify the HTTP 429 response body and rate limit headers."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(
        get_settings(), "rate_limit_ai", "1/minute"
    )
    app.state.limiter.reset()

    r1 = client.post("/ai/analyze-inventory")
    assert r1.status_code == 200

    r2 = client.post("/ai/analyze-inventory")
    assert r2.status_code == 429

    assert "error" in r2.json() or "detail" in r2.json()

    assert "Retry-After" in r2.headers
    assert int(r2.headers["Retry-After"]) >= 0

    assert "X-RateLimit-Limit" in r2.headers
    assert "X-RateLimit-Remaining" in r2.headers
    assert "X-RateLimit-Reset" in r2.headers

    assert int(r2.headers["X-RateLimit-Limit"]) == 1
    assert int(r2.headers["X-RateLimit-Remaining"]) == 0


def test_patch_product_rate_limit_returns_429_when_exceeded(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que PATCH /products/{id} devuelve 429 al superar el límite de escritura."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(get_settings(), "rate_limit_write", "2/minute")
    app.state.limiter.reset()

    create_res = client.post(
        "/products",
        json={
            "name": "Producto Patch Rate",
            "sku": "PATCH-RATE-001",
            "category": "Test",
            "price": 10.0,
            "stock": 5,
            "minimum_stock": 1,
        },
    )
    assert create_res.status_code == 201
    product_id = create_res.json()["id"]

    # 1 POST + 1 PATCH = 2 peticiones (dentro de 2/minute), la 3ra (2do PATCH) debe dar 429
    r_patch_1 = client.patch(f"/products/{product_id}", json={"stock": 6})
    r_patch_2 = client.patch(f"/products/{product_id}", json={"stock": 7})

    assert r_patch_1.status_code == 200
    assert r_patch_2.status_code == 429



def test_rate_limit_ignores_untrusted_forwarded_header(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Changing forwarded headers must not bypass rate limits."""
    from app.config import get_settings
    from app.main import app

    monkeypatch.setattr(
        get_settings(), "rate_limit_ai", "1/minute"
    )
    app.state.limiter.reset()

    r1 = client.post(
        "/ai/analyze-inventory",
        headers={"X-Forwarded-For": "203.0.113.10"},
    )

    r2 = client.post(
        "/ai/analyze-inventory",
        headers={"X-Forwarded-For": "198.51.100.25"},
    )

    r3 = client.post(
        "/ai/analyze-inventory",
        headers={"X-Forwarded-For": "192.0.2.50"},
    )

    r4 = client.post("/ai/analyze-inventory")

    assert r1.status_code == 200
    assert r2.status_code == 429
    assert r3.status_code == 429
    assert r4.status_code == 429


def test_rate_limit_success_response_headers(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Successful responses expose the remaining request quota."""
    from app.config import get_settings

    monkeypatch.setattr(
        get_settings(), "rate_limit_ai", "3/minute"
    )

    r1 = client.post("/ai/analyze-inventory")
    r2 = client.post("/ai/analyze-inventory")

    assert r1.status_code == 200
    assert r2.status_code == 200

    assert int(r1.headers["X-RateLimit-Limit"]) == 3
    assert int(r1.headers["X-RateLimit-Remaining"]) == 2
    assert int(r2.headers["X-RateLimit-Remaining"]) == 1


def test_rate_limit_uses_asgi_client_address():
    """The limiter uses the client address resolved by ASGI."""
    from starlette.requests import Request
    from app.limiter import get_real_ip

    request = Request({
        "type": "http",
        "client": ("203.0.113.10", 12345),
        "headers": [
            (b"x-forwarded-for", b"198.51.100.25"),
        ],
    })

    assert get_real_ip(request) == "203.0.113.10"


def test_rate_limit_handles_missing_client_address():
    """Missing client addresses share a conservative fallback key."""
    from starlette.requests import Request
    from app.limiter import get_real_ip

    request = Request({
        "type": "http",
        "client": None,
        "headers": [],
    })

    assert get_real_ip(request) == "unknown"

def test_cors_exposes_rate_limit_headers(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Allowed browser origins can read rate limit headers."""

    from app.config import get_settings

    settings = get_settings()

    monkeypatch.setattr(
        settings,
        "rate_limit_ai",
        "1/minute",
    )

    origin = settings.parsed_cors_origins[0]

    headers = {"Origin": origin}

    first = client.post(
        "/ai/analyze-inventory",
        headers=headers,
    )

    second = client.post(
        "/ai/analyze-inventory",
        headers=headers,
    )

    assert first.status_code == 200
    assert second.status_code == 429

    expected_headers = {
        "retry-after",
        "x-ratelimit-limit",
        "x-ratelimit-remaining",
        "x-ratelimit-reset",
    }

    for response in (first, second):
        assert (
            response.headers["Access-Control-Allow-Origin"]
            == origin
        )

        exposed_headers = {
            header.strip().lower()
            for header in response.headers[
                "Access-Control-Expose-Headers"
            ].split(",")
        }

        assert expected_headers.issubset(exposed_headers)

    for header in expected_headers:
        assert header in second.headers

def test_cors_exposes_csv_content_disposition(
    client: TestClient,
) -> None:
    """Allowed browser origins can read the CSV filename."""
    from app.config import get_settings

    origin = get_settings().parsed_cors_origins[0]

    response = client.get(
        "/inventory/report",
        headers={"Origin": origin},
    )

    assert response.status_code == 200

    assert (
        response.headers["Access-Control-Allow-Origin"]
        == origin
    )

    exposed_headers = {
        header.strip().lower()
        for header in response.headers[
            "Access-Control-Expose-Headers"
        ].split(",")
    }

    assert "content-disposition" in exposed_headers
    assert "content-disposition" in response.headers

    disposition = response.headers["Content-Disposition"]

    assert "attachment" in disposition.lower()
    assert ".csv" in disposition.lower()
