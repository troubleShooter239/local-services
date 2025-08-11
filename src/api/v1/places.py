from datetime import datetime, UTC, timedelta
from random import choice
from typing import Sequence

from fastapi import APIRouter
from sqlalchemy import and_, case, desc, func, or_, select

from src.models import Place
from src.models.extra import Promotions, Statuses
from src.models.items import SubCategory
from src.schemas.places import FeedResponse, PlaceUpdateDescriptionRequest, UpdatePromotionRequest, \
    UpdateStatusRequest, UpdateSubcategoryRequest, UpdateViewTimeRequest
from ..deps import db_d, get_place_d

router = APIRouter(prefix='/places', tags=['places'])


@router.get('/feed', response_model=FeedResponse)
async def get_feed(db: db_d, limit: int = 20, offset: int = 0) -> Sequence[Place] | None:
    """
    Retrieve a feed of places based on open status, promotion, and creation time.

    Args:
        db (db_d): Database session dependency.
        limit (int): Maximum number of places to return. Defaults to 20.
        offset (int): Number of records to skip. Defaults to 0.

    Returns:
        Sequence[Place] | None: List of places or None if no subcategories exist.
    """
    subcategory_ids = (await db.execute(select(SubCategory.id))).scalars().all()
    if not subcategory_ids:
        return
    now_utc = datetime.now(UTC).time()
    is_open_case = case((
        # 08:00–18:00
        and_(Place.opening_time <= Place.closing_time,
             func.time(now_utc) >= func.time(Place.opening_time),
             func.time(now_utc) <= func.time(Place.closing_time)),
        True
    ), (
        # 22:00–06:00
        and_(Place.opening_time > Place.closing_time,
             or_(
                 func.time(now_utc) >= func.time(Place.opening_time),
                 func.time(now_utc) <= func.time(Place.closing_time)
             )),
        True
    ), else_=False)

    stmt = select(Place).where(
        Place.subcategory_id == choice(subcategory_ids),
        Place.status == Statuses.APPROVED
    ).order_by(
        case((is_open_case == True, 0), else_=1),
        case((Place.tags != None, 0), else_=1),  # with tags
        case(
            (Place.promotion == Promotions.VIP_PIN, 0),
            (Place.promotion == Promotions.RAISE, 1),
            else_=2
        ),
        desc(Place.created_at)  # new ones are higher
    ).offset(offset).limit(limit)
    return (await db.execute(stmt)).scalars().all()


@router.post("/{place_id}/add-view")
async def add_view(place: get_place_d, db: db_d) -> None:
    """Increment the view counter for a place."""
    place.views += 1
    await db.commit()


@router.post("/{place_id}/update-view-time")
async def update_view_time(place: get_place_d, db: db_d, data: UpdateViewTimeRequest) -> None:
    """
    Update the average view time for a place.

    The new average is calculated as:
        (current_total_time + new_time) / total_views
    """
    place.views += 1
    place.view_time = timedelta(seconds=(
                                            place.view_time.total_seconds() * place.views + data.view_time.total_seconds()
                                        ) / place.views)
    await db.commit()


@router.post("/{place_id}/add-route-click")
async def add_route_click(place: get_place_d, db: db_d) -> None:
    """Increment the route click counter for a place."""
    place.route_clicks += 1
    await db.commit()


@router.patch("/{place_id}/update-status")
async def update_status(place: get_place_d, db: db_d, data: UpdateStatusRequest) -> None:
    """Update the status of a place."""
    place.status = data.status
    await db.commit()


@router.patch("/{place_id}/update-description")
async def update_description(place: get_place_d, db: db_d,
                             data: PlaceUpdateDescriptionRequest) -> None:
    """Update one or more description fields for a place."""
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(place, field, value)

    await db.commit()


@router.patch("/{place_id}/update-promotion")
async def update_promotion(place: get_place_d, db: db_d, data: UpdatePromotionRequest) -> None:
    """Update the promotion type for a place."""
    place.promotion = data.promotion
    await db.commit()


@router.patch("/{place_id}/update-subcategory")
async def update_subcategory(place: get_place_d, db: db_d, data: UpdateSubcategoryRequest) -> None:
    """Update the subcategory ID for a place."""
    place.subcategory_id = data.subcategory_id
    await db.commit()
