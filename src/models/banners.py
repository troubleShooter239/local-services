from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .types import int_pk, str_255


class Banner(Base):
    __tablename__ = "banners"
    id: Mapped[int_pk]
    place_id: Mapped[int] = mapped_column(ForeignKey("places.id"))

    picture: Mapped[str_255]
    valid_until: Mapped[datetime]
    redirect_link: Mapped[str_255]

    place: Mapped["Place"] = relationship(back_populates="banners")
