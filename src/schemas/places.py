from datetime import datetime, timedelta

from pydantic import BaseModel

from src.models.extra import Promotions, Statuses, Tags
from .base_orm import BaseOrm


class Places(BaseOrm):
    name: str
    description: str
    main_photo: str
    status: Statuses
    tags: list[Tags] | None = None
    address: str
    rating: float
    opening_time: datetime
    closing_time: datetime


FeedResponse = list[Places] | None


class PlaceUpdateDescriptionRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    main_photo: str | None = None
    address: str | None = None
    opening_time: datetime | None = None
    closing_time: datetime | None = None


class UpdateViewTimeRequest(BaseModel):
    view_time: timedelta


class UpdateStatusRequest(BaseModel):
    status: Statuses


class UpdatePromotionRequest(BaseModel):
    promotion: Promotions | None = None


class UpdateSubcategoryRequest(BaseModel):
    subcategory_id: int
