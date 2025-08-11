from fastapi import APIRouter, UploadFile, status

from src.api.deps import db_d, s3_d, get_business_d
from src.core.config import settings
from src.core.files import upload_file_to_s3
from src.models.businesses import Business
from src.schemas.business import AddBusinessRequest, UpdateBusinessRequest

router = APIRouter(prefix='/business')


@router.post('/', status_code=status.HTTP_201_CREATED)
async def add_business(db: db_d, s3: s3_d, r: AddBusinessRequest, photo: UploadFile):
    """
    Add a new business entry with a photo.

    Args:
        db (db_d): Database session dependency.
        s3 (s3_d): S3 client dependency.
        r (AddBusinessRequest): Business details.
        photo (UploadFile): Photo file.
    """
    photo_url = await upload_file_to_s3(s3, photo, settings.files)
    db.add(Business(photo=photo_url, **r.model_dump()))
    await db.commit()


@router.patch('/{business_id}')
async def upd_business(db: db_d, s3: s3_d, business: get_business_d, r: UpdateBusinessRequest,
                       photo: UploadFile):
    """
    Update business details and optionally replace its photo.
    """
    if photo:
        business.photo = await upload_file_to_s3(s3, photo, settings.files)

    for field, value in r.model_dump(exclude_none=True).items():
        setattr(business, field, value)

    await db.commit()


@router.patch('/{business_id}/upd_photo')
async def upd_pic(db: db_d, s3: s3_d, business: get_business_d, photo: UploadFile):
    """Replace the photo for a business."""
    business.photo = await upload_file_to_s3(s3, photo, settings.files)
    await db.commit()
