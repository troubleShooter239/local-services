from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .extra import Roles
from .types import int_pk, str_name, created_at, updated_at


class User(Base):
    __tablename__ = "users"
    id: Mapped[int_pk]

    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(60), nullable=False)
    surname: Mapped[str_name | None]
    name: Mapped[str_name]
    patronymic: Mapped[str_name | None]
    role: Mapped[Roles]
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    business: Mapped["Business"] = relationship(back_populates="user", cascade="all, delete-orphan")
    favorite_places: Mapped[list["Place"]] = relationship(back_populates="user_favorites",
                                                          secondary='favorites')
    visits: Mapped[list["Visit"]] = relationship(back_populates="user")


class Favorite(Base):
    __tablename__ = "favorites"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete='CASCADE'),
                                         primary_key=True)
    place_id: Mapped[int] = mapped_column(ForeignKey("places.id", ondelete='CASCADE'),
                                          primary_key=True)

    added_at: Mapped[created_at]
    # users: Mapped[list["User"]] = relationship(back_populates="favorites")
    # places: Mapped[list["Place"]] = relationship(back_populates="favorites")


class Visit(Base):
    __tablename__ = "visits"
    id: Mapped[int_pk]
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    place_id: Mapped[int] = mapped_column(ForeignKey("places.id"))

    viewed_at: Mapped[created_at]

    user: Mapped["User"] = relationship(back_populates="visits")
    place: Mapped["Place"] = relationship(back_populates="visits")
