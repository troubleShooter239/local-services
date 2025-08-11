from datetime import datetime

from pydantic import BaseModel


class CreateBannerRequest(BaseModel):
    place_id: int

    valid_until: datetime
    redirect_link: str


class UpdateBannerRequest(BaseModel):
    valid_until: datetime | None = None
    redirect_link: str | None = None
