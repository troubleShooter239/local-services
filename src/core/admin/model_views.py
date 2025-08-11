from sqladmin import ModelView

from src.models import *


class User_(ModelView, model=User):
    column_list = [User.id, User.email, User.role, User.created_at, User.updated_at]
    column_searchable_list = [User.id, User.email]
    column_sortable_list = [User.id, User.created_at, User.updated_at]

    name = "User"
    icon = "fa-solid fa-user"


class Favorite_(ModelView, model=Favorite):
    column_list = [Favorite.user_id, Favorite.place_id, Favorite.added_at]
    column_searchable_list = [Favorite.user_id]
    column_sortable_list = [Favorite.added_at]
    name = "Favorite"
    icon = "fa-solid fa-heart"


class Visit_(ModelView, model=Visit):
    column_list = [Visit.id, Visit.user_id, Visit.place_id, Visit.viewed_at]
    column_searchable_list = [Visit.id]
    column_sortable_list = [Visit.viewed_at, Visit.id]
    name = "Visit"
    icon = "fa-solid fa-eye"


class Category_(ModelView, model=Category):
    column_list = [Category.id, Category.name]
    column_searchable_list = [Category.id, Category.name]
    column_sortable_list = [Category.id]
    name = "Category"
    icon = "fa-solid fa-layer-group"


class SubCategory_(ModelView, model=SubCategory):
    column_list = [SubCategory.id, SubCategory.name, SubCategory.category_id]
    column_searchable_list = [SubCategory.id, SubCategory.name]
    column_sortable_list = [SubCategory.id]
    name = "SubCategory"
    icon = "fa-solid fa-sitemap"


class Place_(ModelView, model=Place):
    column_list = [
        Place.id, Place.name, Place.status, Place.rating,
        Place.created_at, Place.updated_at, Place.business_id,
        Place.subcategory_id
    ]
    column_searchable_list = [Place.id, Place.name, Place.address]
    column_sortable_list = [Place.created_at, Place.updated_at, Place.rating, Place.views]
    name = "Place"
    icon = "fa-solid fa-location-dot"


class Business_(ModelView, model=Business):
    column_list = [Business.id, Business.name, Business.user_id, Business.updated_at]
    column_searchable_list = [Business.id, Business.name]
    column_sortable_list = [Business.updated_at]
    name = "Business"
    icon = "fa-solid fa-briefcase"


class Banner_(ModelView, model=Banner):
    column_list = [Banner.id, Banner.place_id, Banner.valid_until, Banner.redirect_link]
    column_sortable_list = [Banner.valid_until]
    name = "Banner"
    icon = "fa-solid fa-image"
