import os

from redis import Redis


# Worker용 동기 Redis 클라이언트 생성
redis_client = Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    db=int(os.getenv("REDIS_DB", "0")),
    decode_responses=True,
    socket_timeout=None,      # BLPOP 작업 대기 중 소켓 타임아웃 방지
    socket_connect_timeout=5, # Redis 최초 연결 제한 시간(초)
)