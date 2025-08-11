from fastapi import APIRouter, UploadFile
from fastapi.responses import StreamingResponse

from src.core.config import settings
from src.core.files import download_file_from_s3, upload_file_to_s3
from ..deps import s3_d

router = APIRouter(prefix='/files', tags=['s3'])


@router.post('/')
async def upload(s3: s3_d, file: UploadFile) -> dict[str, str]:
    """
    Upload a file to S3 storage.

    Args:
        s3 (s3_d): S3 client dependency.
        file (UploadFile): File to upload.

    Returns:
        dict[str, str]: Uploaded filename.
    """
    return {
        'filename': await upload_file_to_s3(s3, file, settings.files),
    }


@router.get('/{obj_name}')
async def download(s3: s3_d, obj_name: str):
    """
    Download a file from S3 storage.

    Args:
        s3 (s3_d): S3 client dependency.
        obj_name (str): Object name in S3.

    Returns:
        StreamingResponse: File stream for download.
    """
    content = await download_file_from_s3(s3, obj_name)
    return StreamingResponse(
        content,  # !BytesIO(content)
        headers={
            'Content-Disposition': f'attachment; filename="{obj_name}"'
        },
        media_type='application/octet-stream'
    )
