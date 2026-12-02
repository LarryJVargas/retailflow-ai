
from fastapi import APIRouter, Depends, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.data.seed_products import PROTECTED_SKUS
from app.database import get_db
from app.models.ai_usage import AIUsage
from app.models.product import Product
from app.schemas.demo import (
    DemoAIStatus,
    DemoCatalogStatus,
    DemoStatusResponse,
)
from app.services.ai_budget_service import get_current_usage_date


router = APIRouter(
    prefix="/demo",
    tags=["Demo"],
)


@router.get(
    "/status",
    response_model=DemoStatusResponse,
    summary="Get public demo configuration and usage",
)
def get_demo_status(
    response: Response,
    db: Session = Depends(get_db),
) -> DemoStatusResponse:
    """Expose public demo restrictions and current usage."""

    response.headers["Cache-Control"] = "no-store"

    settings = get_settings()

    if not settings.demo_mode:
        return DemoStatusResponse(demo_mode=False)

    current_products = db.scalar(
        select(func.count()).select_from(Product)
    ) or 0

    usage = db.get(
        AIUsage,
        get_current_usage_date(),
    )

    used_today = usage.request_count if usage else 0

    daily_limit = settings.demo_ai_daily_limit

    return DemoStatusResponse(
        demo_mode=True,
        catalog=DemoCatalogStatus(
            max_products=settings.demo_max_products,
            current_products=current_products,
            protected_skus=sorted(PROTECTED_SKUS),
        ),
        ai=DemoAIStatus(
            daily_limit=daily_limit,
            used_today=used_today,
            remaining_today=max(
                0,
                daily_limit - used_today,
            ),
        ),
    )
