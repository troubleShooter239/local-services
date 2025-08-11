from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, relationship, mapped_column

from src.models.base import Base
from .types import int_pk, str_name, updated_at, str_255


class Business(Base):
    __tablename__ = "businesses"
    id: Mapped[int_pk]
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    name: Mapped[str_name]
    description: Mapped[str_255]
    photo: Mapped[str_255 | None]
    updated_at: Mapped[updated_at]

    user: Mapped["User"] = relationship(back_populates="business")
    places: Mapped[list["Place"]] = relationship(back_populates="business",
                                                 cascade="all, delete-orphan")
