from datetime import UTC, datetime

from fastapi import APIRouter, UploadFile, status
from sqlalchemy import select

from src.core.config import settings
from src.core.files import upload_file_to_s3
from src.models.banners import Banner
from src.schemas.banners import CreateBannerRequest, UpdateBannerRequest
from ..deps import db_d, get_banner_d, s3_d

# TODO: add background tasks and return http202

router = APIRouter(prefix='/banners', tags=['banners'])


@router.post('/', status_code=status.HTTP_201_CREATED)
async def add_banner(db: db_d, s3: s3_d, r: CreateBannerRequest, picture: UploadFile):
    """
    Create a new banner.

    Args:
        db (AsyncSession): SQLAlchemy async database session.
        s3 (Any): S3 client instance for file uploads.
        r (CreateBannerRequest): Banner creation request schema.
        picture (UploadFile): Image file to upload.

    Returns:
        None
    """
    picture_url = await upload_file_to_s3(s3, picture, settings.files)
    db.add(Banner(picture=picture_url, **r.model_dump()))
    await db.commit()


@router.get('/valid')
async def get_valid(db: db_d):
    """
    Retrieve all banners that are still valid.

    Args:
        db (AsyncSession): SQLAlchemy async database session.

    Returns:
        list[Banner]: List of banners with valid_until >= current UTC datetime.
    """
    stmt_banners = select(Banner).where(Banner.valid_until >= datetime.now(UTC))
    return (await db.execute(stmt_banners)).scalars().all()


@router.patch('/{banner_id}')
async def upd_banner(db: db_d, s3: s3_d, banner: get_banner_d, r: UpdateBannerRequest,
                     picture: UploadFile | None = None):
    """
    Update banner details and optionally its picture.

    Args:
        db (AsyncSession): SQLAlchemy async database session.
        s3 (Any): S3 client instance for file uploads.
        banner (Banner): Banner instance retrieved from DB.
        r (UpdateBannerRequest): Update request schema.
        picture (UploadFile | None): Optional new banner image.

    Returns:
        None
    """
    if picture:
        banner.picture = await upload_file_to_s3(s3, picture, settings.files)

    for field, value in r.model_dump(exclude_none=True).items():
        setattr(banner, field, value)

    await db.commit()


@router.patch('/{banner_id}/upd_pic')
async def upd_pic(db: db_d, s3: s3_d, banner: get_banner_d, picture: UploadFile):
    """
    Update only the picture of a banner.

    Args:
        db (AsyncSession): SQLAlchemy async database session.
        s3 (Any): S3 client instance for file uploads.
        banner (Banner): Banner instance retrieved from DB.
        picture (UploadFile): New banner image file.

    Returns:
        None
    """
    banner.picture = await upload_file_to_s3(s3, picture, settings.files)
    await db.commit()
