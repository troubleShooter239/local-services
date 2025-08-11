from datetime import datetime, timedelta

from sqlalchemy import ARRAY, Enum, ForeignKey, Interval
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .extra import Promotions, Statuses, Tags
from .types import int_pk, str_name, str_255, created_at, updated_at


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int_pk]

    name: Mapped[str_name]

    subcategories: Mapped[list["SubCategory"]] = relationship(back_populates="category",
                                                              cascade="all, delete-orphan")


class SubCategory(Base):
    __tablename__ = "subcategories"
    id: Mapped[int_pk]
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    name: Mapped[str_name]

    category: Mapped["Category"] = relationship(back_populates="subcategories")
    places: Mapped[list["Place"]] = relationship(back_populates="subcategory")


class Place(Base):
    __tablename__ = "places"
    id: Mapped[int_pk]
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id"))
    subcategory_id: Mapped[int] = mapped_column(ForeignKey("subcategories.id"))

    name: Mapped[str_name]
    description: Mapped[str_255]
    main_photo: Mapped[str_255]
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]
    status: Mapped[Statuses]
    tags: Mapped[list[Tags] | None] = mapped_column(ARRAY(Enum(Tags)))
    address: Mapped[str]
    rating: Mapped[float] = mapped_column(default=0.0)
    opening_time: Mapped[datetime]
    closing_time: Mapped[datetime]
    promotion: Mapped[Promotions | None]

    views: Mapped[int] = mapped_column(default=0)
    view_time: Mapped[timedelta] = mapped_column(Interval, default=timedelta(0))
    route_clicks: Mapped[int] = mapped_column(default=0)

    business: Mapped["Business"] = relationship(back_populates="places")
    subcategory: Mapped["SubCategory"] = relationship(back_populates="places")
    user_favorites: Mapped[list["User"]] = relationship(back_populates="favorite_places",
                                                        secondary="favorites")
    visits: Mapped[list["Visit"]] = relationship(back_populates="place")
    banners: Mapped[list["Banner"]] = relationship(back_populates="place")
