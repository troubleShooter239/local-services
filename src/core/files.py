"""File upload and download utilities for S3 storage."""
from uuid import uuid4

from aiobotocore.response import StreamingBody
from botocore.exceptions import ClientError
from fastapi import HTTPException, UploadFile, status
from loguru import logger
from magic import from_buffer

from .config import FilesSettings
from .s3 import S3Client


async def upload_file_to_s3(s3: S3Client, file: UploadFile, settings: FilesSettings) -> str:
    """
    Validate and upload a file to S3.

    Args:
        s3 (S3Client): Configured S3 client instance.
        file (UploadFile): Uploaded file object from FastAPI.
        settings (FilesSettings): File settings including size and type limits.

    Returns:
        str: Generated file name in S3.

    Raises:
        HTTPException: If file size or type is invalid.
    """
    contents = await file.read()
    if not 0 < len(contents) <= settings.max_size:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, 'Supported file size is 0 - 1 MB')
    file_type = from_buffer(contents, mime=True)
    if file_type not in settings.supported_file_types:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f'Unsupported file type: {file_type}. Supported types are {settings.supported_file_types}'
        )
    file_name = f'{uuid4()}.{settings.supported_file_types[file_type]}'
    await s3.upload(file_name, contents)
    return file_name


async def download_file_from_s3(s3: S3Client, obj_name: str) -> StreamingBody:
    """
    Download a file from S3 by object name.

    Args:
        s3 (S3Client): Configured S3 client instance.
        obj_name (str): File key in S3.

    Returns:
        StreamingBody: Streaming content of the file.

    Raises:
        HTTPException: If file is not found.
        Exception: For unexpected errors.
    """
    try:
        return await s3.download(obj_name)
    except ClientError as e:
        error = e.response.get('Error')
        if not error:
            logger.error(f"Unexpected error response: {e.response}")
            raise
        code = error.get('Code')
        if not code:
            logger.error(f"Unexpected error response: {e.response}")
            raise

        if code == 'NoSuchKey':
            logger.warning(f"Object '{obj_name}' not found in bucket '{s3.bucket_name}'")
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Object '{obj_name}' not found")

        logger.error(f"ClientError: {e}")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error during S3 download: {e}")
        raise
