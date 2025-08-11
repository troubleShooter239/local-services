"""
Utility modules for S3 file storage, Redis caching, email sending, file operations,
and user authentication.

This set of modules provides:
    - S3Client: Asynchronous client for S3-compatible object storage.
    - Redis client configuration.
    - Email sending helper with FastAPI background tasks.
    - File upload/download functions with validation.
    - User database queries and authentication logic.
"""
from contextlib import asynccontextmanager
from uuid import uuid4

from aiobotocore.response import StreamingBody
from aiobotocore.session import get_session

from src.core.config import S3Settings


class S3Client:
    """Asynchronous client for interacting with S3-compatible object storage."""
    def __init__(self, settings: S3Settings):
        """
        Initialize the S3 client with configuration settings.

        Args:
            settings (S3Settings): Object containing S3 configuration values.
        """
        self.bucket_name = settings.bucket_name
        self._aws_access_key_id = settings.aws_access_key_id
        self._aws_secret_access_key = settings.aws_secret_access_key
        self._endpoint_url = settings.endpoint_url

        self._session = get_session()

    @asynccontextmanager
    async def get_client(self):
        """Async context manager to obtain an S3 client instance."""
        async with self._session.create_client(
            's3',
            aws_access_key_id=self._aws_access_key_id,
            aws_secret_access_key=self._aws_secret_access_key,
            endpoint_url=self._endpoint_url,
        ) as client:
            yield client

    def generate_key(self, prefix: str = "") -> str:
        """Generate a unique object key for S3 storage."""
        return f"{prefix}{uuid4()}"

    async def upload(self, obj_name: str, obj: str | bytes | StreamingBody) -> None:
        """
        Upload an object to the configured S3 bucket.

        Args:
            obj_name (str): The name (key) of the object in the bucket.
            obj (str | bytes | StreamingBody): The object data.
        """
        async with self.get_client() as client:
            await client.put_object(Bucket=self.bucket_name, Key=obj_name, Body=obj)

    async def download(self, obj_name: str) -> StreamingBody:
        """
        Download an object from S3.

        Args:
            obj_name (str): The name (key) of the object to retrieve.

        Returns:
            StreamingBody: Streaming object body from S3.
        """
        async with self.get_client() as client:
            return (await client.get_object(Bucket=self.bucket_name, Key=obj_name))['Body']
