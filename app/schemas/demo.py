
from typing import Literal

from pydantic import BaseModel, Field


class DemoCatalogStatus(BaseModel):
    max_products: int = Field(ge=0)
    current_products: int = Field(ge=0)
    protected_skus: list[str]


class DemoAIStatus(BaseModel):
    daily_limit: int = Field(ge=0)
    used_today: int = Field(ge=0)
    remaining_today: int = Field(ge=0)
    reset_timezone: Literal["UTC"] = "UTC"


class DemoStatusResponse(BaseModel):
    demo_mode: bool
    catalog: DemoCatalogStatus | None = None
    ai: DemoAIStatus | None = None
