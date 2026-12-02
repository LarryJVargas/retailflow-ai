"""PostgreSQL integration tests for concurrent demo operations."""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

import app.main as main_module
from app.config import get_settings
from app.data.seed_products import SAMPLE_PRODUCTS
from app.database import Base, get_db
from app.demo import ensure_catalog_capacity
from app.main import app
from app.models.ai_usage import AIUsage
from app.models.product import Product
from app.services import ai_budget_service
from app.services.ai_budget_service import reserve_ai_request


TEST_USAGE_DATE = date(2026, 1, 1)


# ---------------------------------------------------------
# PostgreSQL fixtures
# ---------------------------------------------------------


@pytest.fixture
def pg_engine():
    """Create an isolated PostgreSQL schema for each test."""

    raw_url = os.environ.get("TEST_POSTGRES_URL")

    if not raw_url:
        pytest.skip("TEST_POSTGRES_URL is not configured.")

    url = make_url(raw_url)

    # Safety guard: never run against production.
    if (
        url.drivername != "postgresql+psycopg2"
        or url.host != "127.0.0.1"
        or url.port != 5433
        or url.database != "retailflow_test"
        or url.username != "retailflow_test"
        or url.query
    ):
        pytest.fail(
            "Unsafe PostgreSQL test configuration. "
            "Only the dedicated local database is allowed."
        )

    schema = f"test_{uuid4().hex}"

    admin_engine = create_engine(
        url,
        connect_args={"connect_timeout": 5},
    )

    engine = None
    schema_created = False

    try:
        with admin_engine.begin() as connection:
            database, user = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()

            assert database == "retailflow_test"
            assert user == "retailflow_test"

            connection.execute(
                text(f'CREATE SCHEMA "{schema}"')
            )

        schema_created = True

        engine = create_engine(
            url,
            pool_size=20,
            max_overflow=0,
            pool_timeout=15,
            pool_pre_ping=True,
            connect_args={
                "connect_timeout": 5,
                "options": (
                    f"-c search_path={schema} "
                    "-c statement_timeout=15000 "
                    "-c lock_timeout=10000"
                ),
            },
        )

        Base.metadata.create_all(bind=engine)

        yield engine

    finally:
        if engine is not None:
            engine.dispose()

        try:
            if schema_created:
                with admin_engine.begin() as connection:
                    connection.execute(
                        text(f'DROP SCHEMA "{schema}" CASCADE')
                    )
        finally:
            admin_engine.dispose()


@pytest.fixture
def pg_session_factory(pg_engine):
    """Provide independent sessions for concurrent workers."""

    return sessionmaker(
        bind=pg_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture
def demo_settings(monkeypatch):
    """Configure demo mode without using Gemini."""

    settings = get_settings()

    monkeypatch.setattr(settings, "demo_mode", True)
    monkeypatch.setattr(settings, "demo_max_products", 15)
    monkeypatch.setattr(settings, "demo_ai_daily_limit", 10)
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "rate_limit_write", "1000/minute")

    # Prevent date changes during concurrency tests.
    monkeypatch.setattr(
        ai_budget_service,
        "get_current_usage_date",
        lambda: TEST_USAGE_DATE,
    )

    return settings


@pytest.fixture
def pg_client(
    pg_engine,
    pg_session_factory,
    demo_settings,
    monkeypatch,
):
    """Use the real API with a PostgreSQL session per request."""

    def override_get_db():
        with pg_session_factory() as session:
            yield session

    monkeypatch.setattr(main_module, "engine", pg_engine)

    app.state.limiter.reset()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.state.limiter.reset()


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------


def run_concurrently(worker, workers):
    """Start multiple workers at the same synchronization point."""

    barrier = Barrier(workers)

    def synchronized_worker(index):
        barrier.wait(timeout=15)
        return worker(index)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(synchronized_worker, index)
            for index in range(workers)
        ]

        return [
            future.result(timeout=30)
            for future in futures
        ]


def product_payload(sku):
    return {
        "name": "Concurrency Test Product",
        "sku": sku,
        "category": "Test",
        "price": 100.0,
        "stock": 10,
        "minimum_stock": 5,
    }


def seed_original_catalog(session_factory):
    with session_factory() as session:
        session.add_all(
            [
                Product(**product)
                for product in SAMPLE_PRODUCTS
            ]
        )
        session.commit()


def count_products(session_factory):
    with session_factory() as session:
        return session.scalar(
            select(func.count()).select_from(Product)
        )


def get_usage_count(session_factory):
    with session_factory() as session:
        usage = session.get(AIUsage, TEST_USAGE_DATE)

        return usage.request_count if usage else 0


# ---------------------------------------------------------
# CT-01: Concurrent creation with one available slot
# ---------------------------------------------------------


def test_concurrent_creation_with_one_available_slot(
    pg_client,
    pg_session_factory,
):
    seed_original_catalog(pg_session_factory)

    assert count_products(pg_session_factory) == 14

    def worker(index):
        response = pg_client.post(
            "/products",
            json=product_payload(f"CONCURRENT-{index:03d}"),
        )
        return response.status_code

    results = run_concurrently(worker, workers=5)

    assert results.count(201) == 1
    assert results.count(409) == 4
    assert count_products(pg_session_factory) == 15


# ---------------------------------------------------------
# CT-02: Concurrent creation with a full catalog
# ---------------------------------------------------------


def test_concurrent_creation_with_full_catalog(
    pg_client,
    pg_session_factory,
):
    seed_original_catalog(pg_session_factory)

    response = pg_client.post(
        "/products",
        json=product_payload("FILL-CATALOG-001"),
    )

    assert response.status_code == 201
    assert count_products(pg_session_factory) == 15

    def worker(index):
        response = pg_client.post(
            "/products",
            json=product_payload(f"FULL-{index:03d}"),
        )
        return response.status_code

    results = run_concurrently(worker, workers=5)

    assert results == [409] * 5
    assert count_products(pg_session_factory) == 15


# ---------------------------------------------------------
# CT-03: Concurrent creation with duplicate SKUs
# ---------------------------------------------------------


def test_concurrent_duplicate_sku_creation(
    pg_client,
    pg_session_factory,
    demo_settings,
):
    demo_settings.demo_max_products = 50

    def worker(index):
        response = pg_client.post(
            "/products",
            json=product_payload("DUPLICATE-001"),
        )
        return response.status_code

    results = run_concurrently(worker, workers=5)

    assert results.count(201) == 1
    assert results.count(409) == 4

    with pg_session_factory() as session:
        products = session.scalars(
            select(Product).where(
                Product.sku == "DUPLICATE-001"
            )
        ).all()

        assert len(products) == 1

    assert count_products(pg_session_factory) == 1


# ---------------------------------------------------------
# CT-04: Concurrent AI reservations near the daily limit
# ---------------------------------------------------------


def test_concurrent_ai_reservations_respect_daily_limit(
    pg_session_factory,
    demo_settings,
):
    with pg_session_factory() as session:
        session.add(
            AIUsage(
                usage_date=TEST_USAGE_DATE,
                request_count=9,
            )
        )
        session.commit()

    def worker(index):
        with pg_session_factory() as session:
            return reserve_ai_request(session)

    results = run_concurrently(worker, workers=5)

    assert results.count(True) == 1
    assert results.count(False) == 4
    assert get_usage_count(pg_session_factory) == 10


# ---------------------------------------------------------
# CT-05: Concurrent creation of the daily usage counter
# ---------------------------------------------------------


def test_concurrent_daily_counter_creation(
    pg_session_factory,
    demo_settings,
):
    assert get_usage_count(pg_session_factory) == 0

    def worker(index):
        with pg_session_factory() as session:
            return reserve_ai_request(session)

    results = run_concurrently(worker, workers=20)

    assert results.count(True) == 10
    assert results.count(False) == 10

    with pg_session_factory() as session:
        records = session.scalars(
            select(AIUsage)
        ).all()

        assert len(records) == 1
        assert records[0].usage_date == TEST_USAGE_DATE
        assert records[0].request_count == 10


# ---------------------------------------------------------
# CT-06: Persistence across independent connections
# ---------------------------------------------------------


def test_ai_budget_persists_across_connections(
    pg_engine,
    pg_session_factory,
    demo_settings,
):
    with pg_session_factory() as session:
        for _ in range(4):
            assert reserve_ai_request(session) is True

    # Close pooled connections to force a new connection.
    pg_engine.dispose()

    assert get_usage_count(pg_session_factory) == 4

    with pg_session_factory() as session:
        for _ in range(6):
            assert reserve_ai_request(session) is True

        assert reserve_ai_request(session) is False

    pg_engine.dispose()

    assert get_usage_count(pg_session_factory) == 10


# ---------------------------------------------------------
# CT-07: Transaction rollback releases the catalog lock
# ---------------------------------------------------------


def test_catalog_lock_released_after_rollback(
    pg_session_factory,
    demo_settings,
):
    seed_original_catalog(pg_session_factory)

    with pg_session_factory() as first_session:
        with pg_session_factory() as second_session:

            ensure_catalog_capacity(first_session)

            first_session.add(
                Product(
                    **product_payload("ROLLBACK-001")
                )
            )
            first_session.flush()

            # A different connection cannot acquire the lock.
            acquired = second_session.scalar(
                text(
                    "SELECT pg_try_advisory_xact_lock(:lock_id)"
                ),
                {"lock_id": 20261130},
            )

            assert acquired is False

            second_session.rollback()
            first_session.rollback()

            # The rollback must release the transaction lock.
            acquired_after_rollback = second_session.scalar(
                text(
                    "SELECT pg_try_advisory_xact_lock(:lock_id)"
                ),
                {"lock_id": 20261130},
            )

            assert acquired_after_rollback is True

            ensure_catalog_capacity(second_session)

            second_session.add(
                Product(
                    **product_payload("AFTER-ROLLBACK-001")
                )
            )
            second_session.commit()

    assert count_products(pg_session_factory) == 15

    with pg_session_factory() as session:
        rolled_back_product = session.scalar(
            select(Product).where(
                Product.sku == "ROLLBACK-001"
            )
        )

        assert rolled_back_product is None