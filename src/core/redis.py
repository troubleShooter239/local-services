"""Redis client initialization."""
from redis.asyncio import Redis

from .config import settings

redis_client = Redis(
    host=settings.redis.host,
    port=settings.redis.port,
    decode_responses=settings.redis.decode_responses
)
