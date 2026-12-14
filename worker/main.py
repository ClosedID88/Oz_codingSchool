import json
import logging
from threading import Event, Thread
from uuid import uuid4

from worker.model import MODEL_NAME, load_model, predict
from worker.redis_client import redis_client
from worker.recovery import maintain_heartbeat, recover_tasks


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI와 동일한 작업 큐 및 결과 채널 사용
TASK_QUEUE = "ai:prediction:queue"
RESULT_CHANNEL_PREFIX = "ai:prediction:result:"

# 미완료 작업 복구 설정
PROCESSING_QUEUE_PREFIX = "ai:prediction:processing:"
HEARTBEAT_KEY_PREFIX = "ai:prediction:heartbeat:"
HEARTBEAT_INTERVAL = 2   # Worker 생존 신호 전송 주기(초)
HEARTBEAT_TTL = 6        # Worker 생존 신호 만료 시간(초)

# Worker마다 고유한 ID 및 Processing Queue 생성
WORKER_ID = str(uuid4())
PROCESSING_QUEUE = f"{PROCESSING_QUEUE_PREFIX}{WORKER_ID}"

# AI 예측 결과 임시 보관 설정
RESULT_KEY_PREFIX = "ai:prediction:stored-result:"
RESULT_TTL = 300  # 예측 결과 보관 시간(초)


def process_task(task: dict, task_data: str) -> None:
    task_id = task["task_id"]
    result_channel = f"{RESULT_CHANNEL_PREFIX}{task_id}"
    result_key = f"{RESULT_KEY_PREFIX}{task_id}"

    try:
        # 요청한 모델과 Worker의 모델이 일치하는지 확인
        if task["ai_model"] != MODEL_NAME:
            raise ValueError("지원하지 않는 AI 모델입니다.")

        # 폐렴 예측 수행
        result = predict(task["image_path"])

    except Exception:
        logger.exception("AI 예측 실패: task_id=%s", task_id)
        result = {"error": "AI 예측에 실패했습니다."}

    result_data = json.dumps(result)

    # 결과 보관, 전달 및 작업 완료 처리를 하나의 트랜잭션으로 실행
    with redis_client.pipeline(transaction=True) as pipe:
        pipe.set(result_key, result_data, ex=RESULT_TTL)
        pipe.publish(result_channel, result_data)
        pipe.lrem(PROCESSING_QUEUE, 1, task_data)
        pipe.execute()

    logger.info("작업 처리 완료: task_id=%s", task_id)


def main() -> None:
    heartbeat_key = f"{HEARTBEAT_KEY_PREFIX}{WORKER_ID}"
    stop_event = Event()
    heartbeat_thread = None

    try:
        redis_client.ping()
        logger.info("Redis 연결 성공")

        # Worker 시작 시 모델을 한 번만 로딩
        load_model()
        logger.info("AI 모델 로딩 완료: %s", MODEL_NAME)

        # 최초 생존 신호 등록
        redis_client.set(heartbeat_key, "alive", ex=HEARTBEAT_TTL)

        # 별도 Thread에서 Worker 생존 신호 갱신
        heartbeat_thread = Thread(
            target=maintain_heartbeat,
            args=(
                heartbeat_key,
                HEARTBEAT_INTERVAL,
                HEARTBEAT_TTL,
                stop_event,
            ),
            daemon=True,
        )
        heartbeat_thread.start()

        logger.info("Worker 시작: worker_id=%s", WORKER_ID)

        while True:
            # 비정상 종료된 Worker의 미완료 작업 복구
            recover_tasks(
                TASK_QUEUE,
                PROCESSING_QUEUE_PREFIX,
                HEARTBEAT_KEY_PREFIX,
            )

            # 작업을 Task Queue에서 Processing Queue로 이동
            task_data = redis_client.blmove(
                TASK_QUEUE,
                PROCESSING_QUEUE,
                timeout=2,
                src="LEFT",
                dest="RIGHT",
            )

            if task_data is None:
                continue

            try:
                task = json.loads(task_data)
                process_task(task, task_data)

            except (ValueError, KeyError, TypeError):
                logger.exception("잘못된 작업 데이터입니다.")

                # 잘못된 작업은 재처리하지 않도록 제거
                redis_client.lrem(PROCESSING_QUEUE, 1, task_data)

    except KeyboardInterrupt:
        logger.info("AI Worker 종료")

    finally:
        # Heartbeat Thread 종료
        stop_event.set()

        if heartbeat_thread is not None:
            heartbeat_thread.join()

        # Worker 생존 신호 제거
        redis_client.delete(heartbeat_key)
        redis_client.close()


if __name__ == "__main__":
    main()