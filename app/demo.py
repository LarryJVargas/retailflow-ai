
from fastapi import HTTPException, status

from app.config import get_settings
from app.data.seed_products import PROTECTED_SKUS
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models.product import Product

def is_protected_product(sku: str) -> bool:
    """Determine whether a SKU belongs to the original demo catalog."""
    return sku in PROTECTED_SKUS


def ensure_product_is_mutable(sku: str) -> None:
    """Prevent modifications to protected products in demo mode."""
    if get_settings().demo_mode and is_protected_product(sku):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Original demo products cannot be modified or deleted.",
        )


def ensure_sku_is_available(sku: str) -> None:
    """Prevent visitors from assigning reserved SKUs in demo mode."""
    if get_settings().demo_mode and is_protected_product(sku):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This SKU is reserved for the original demo catalog.",
        )


def ensure_catalog_capacity(db: Session) -> None:
    """Enforce the maximum catalog size in demo mode."""
    settings = get_settings()

    if not settings.demo_mode:
        return

    # Serialize concurrent product creations in PostgreSQL.
    if db.get_bind().dialect.name == "postgresql":
        db.execute(
            text("SELECT pg_advisory_xact_lock(:lock_id)"),
            {"lock_id": 20261130},
        )

    total_products = db.scalar(
        select(func.count()).select_from(Product)
    ) or 0

    if total_products >= settings.demo_max_products:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Demo catalog capacity reached. "
                f"Maximum: {settings.demo_max_products} products."
            ),
        )
