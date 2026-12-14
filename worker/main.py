import json
import logging

from worker.model import MODEL_NAME, load_model, predict
from worker.redis_client import redis_client


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI와 동일한 작업 큐 및 결과 채널 사용
TASK_QUEUE = "ai:prediction:queue"
RESULT_CHANNEL_PREFIX = "ai:prediction:result:"


def process_task(task: dict) -> None:
    task_id = task["task_id"]
    result_channel = f"{RESULT_CHANNEL_PREFIX}{task_id}"

    try:
        # 요청한 모델과 Worker의 모델이 일치하는지 확인
        if task["ai_model"] != MODEL_NAME:
            raise ValueError("지원하지 않는 AI 모델입니다.")

        # 폐렴 예측 수행
        result = predict(task["image_path"])

    except Exception:
        logger.exception("AI 예측 실패: task_id=%s", task_id)
        result = {"error": "AI 예측에 실패했습니다."}

    # 예측 결과를 FastAPI에 전달
    redis_client.publish(result_channel, json.dumps(result))
    logger.info("작업 처리 완료: task_id=%s", task_id)


def main() -> None:
    try:
        redis_client.ping()
        logger.info("Redis 연결 성공")

        # Worker 시작 시 모델을 한 번만 로딩
        load_model()
        logger.info("AI 모델 로딩 완료: %s", MODEL_NAME)

        while True:
            # 작업이 들어올 때까지 대기 후 큐에서 제거
            _, task_data = redis_client.blpop(TASK_QUEUE, timeout=0)

            try:
                task = json.loads(task_data)
                process_task(task)
            except (ValueError, KeyError, TypeError):
                logger.exception("잘못된 작업 데이터입니다.")

    except KeyboardInterrupt:
        logger.info("AI Worker 종료")

    finally:
        redis_client.close()


if __name__ == "__main__":
    main()