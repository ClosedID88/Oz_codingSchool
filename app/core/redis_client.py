from redis.asyncio import Redis

from app.core.config import settings


# 비동기 Redis 클라이언트 생성
redis_client = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True,
)