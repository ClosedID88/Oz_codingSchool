import logging
from threading import Event

from worker.redis_client import redis_client


logger = logging.getLogger(__name__)


# Worker의 생존 신호 갱신
def maintain_heartbeat(
    heartbeat_key: str,
    interval: int,
    ttl: int,
    stop_event: Event,
) -> None:
    while not stop_event.is_set():
        redis_client.set(heartbeat_key, "alive", ex=ttl)
        stop_event.wait(interval)


# 비정상 종료된 Worker의 미완료 작업 복구
def recover_tasks(
    task_queue: str,
    processing_queue_prefix: str,
    heartbeat_key_prefix: str,
) -> None:
    for processing_queue in redis_client.scan_iter(
        match=f"{processing_queue_prefix}*"
    ):
        worker_id = processing_queue.removeprefix(
            processing_queue_prefix
        )
        heartbeat_key = f"{heartbeat_key_prefix}{worker_id}"

        # Worker 생존 확인 및 작업 복구를 원자적으로 수행
        recovered_count = redis_client.eval(
            """
            if redis.call('EXISTS', KEYS[1]) == 1 then
                return 0
            end

            local count = 0

            while redis.call(
                'LMOVE', KEYS[2], KEYS[3], 'RIGHT', 'LEFT'
            ) do
                count = count + 1
            end

            return count
            """,
            3,
            heartbeat_key,
            processing_queue,
            task_queue,
        )

        if recovered_count:
            logger.warning(
                "미완료 작업 복구: worker_id=%s, count=%s",
                worker_id,
                recovered_count,
            )