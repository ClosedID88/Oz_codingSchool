import asyncio
import json
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.core.config import XRAY_DIR
from app.core.redis_client import redis_client
from app.models.medical_record import MedicalRecord
from app.models.ai_analysis_results import AIAnalysisResult
from app.repositories import ai_analysis_repository, medical_record_repository

logger = logging.getLogger(__name__)

MODEL_NAME = "SimpleCNN-Pneumonia-v1"

# AI 작업 큐 및 결과 수신 설정 (Worker와 동일하게 사용)
TASK_QUEUE = "ai:prediction:queue"
RESULT_CHANNEL_PREFIX = "ai:prediction:result:"
PREDICTION_TIMEOUT = 10  # 결과 수신 최대 대기 시간(초)


# ===== 공통 (뼈대) =====
def xray_url_to_path(image_url: str) -> Path:
    """DB에 저장된 X-Ray 주소(/media/xrays/파일명)를 실제 파일 경로(media/xrays/파일명)로 바꿈"""
    file_name = Path(image_url).name                  # "/media/xrays/abc.png" → "abc.png"
    return XRAY_DIR / file_name


async def get_record_or_404(
    db: AsyncSession,
    record_id: int,
) -> tuple[MedicalRecord, str | None]:
    result = await medical_record_repository.get_medical_record_with_xray(
        db, record_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="존재하지 않는 진료기록입니다.",
        )

    return result


def verify_image(image_path: Path) -> None:
    with Image.open(image_path) as image:
        image.verify()


async def request_prediction(image_path: Path) -> dict:
    task_id = str(uuid4())
    result_channel = f"{RESULT_CHANNEL_PREFIX}{task_id}"

    task = {
        "task_id": task_id,
        "image_path": str(image_path),
        "ai_model": MODEL_NAME,
    }

    async with redis_client.pubsub() as pubsub:
        async with asyncio.timeout(PREDICTION_TIMEOUT):
            # 결과 채널을 먼저 구독하고 구독 완료 확인
            await pubsub.subscribe(result_channel)

            while True:
                message = await pubsub.get_message(timeout=1.0)

                if message and message["type"] == "subscribe":
                    break

            # Redis Queue에 AI 작업 등록
            await redis_client.rpush(TASK_QUEUE, json.dumps(task))

            # Worker가 전달한 예측 결과 수신
            while True:
                message = await pubsub.get_message(
                    ignore_subscribe_messages=True,
                    timeout=1.0,
                )

                if message and message["type"] == "message":
                    result = json.loads(message["data"])

                    if result.get("error"):
                        raise RuntimeError(result["error"])

                    return result


# ===== 3.1 폐렴 예측 실행 [B] =====
async def predict_pneumonia(
    db: AsyncSession,
    record_id: int,
) -> AIAnalysisResult:

    _, xray_image_url = await get_record_or_404(db, record_id)

    existing_result = await ai_analysis_repository.get_result_by_record_and_model(
        db,
        record_id,
        MODEL_NAME,
    )
    if existing_result is not None:
        return existing_result

    if xray_image_url is None:
        raise HTTPException(
            status_code=400,
            detail="등록된 X-ray 이미지가 없습니다.",
        )

    image_path = xray_url_to_path(xray_image_url)
    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="X-ray 이미지 파일을 찾을 수 없습니다.",
        )

    try:
        await run_in_threadpool(verify_image, image_path)
        prediction = await request_prediction(image_path)

    except TimeoutError as exc:
        logger.exception("AI 예측 응답 시간 초과: record_id=%s", record_id)
        raise HTTPException(
            status_code=504,
            detail="AI 예측 응답 시간이 초과되었습니다.",
        ) from exc

    except RedisError as exc:
        logger.exception("Redis 작업 요청 실패: record_id=%s", record_id)
        raise HTTPException(
            status_code=503,
            detail="AI 예측 서비스를 사용할 수 없습니다.",
        ) from exc

    except (UnidentifiedImageError, OSError, ValueError) as exc:
        logger.exception("X-Ray 이미지 처리에 실패했습니다: %s", image_path)
        raise HTTPException(
            status_code=500,
            detail="이미지 처리에 실패했습니다.",
        ) from exc

    except RuntimeError as exc:
        logger.exception("AI 예측에 실패했습니다: record_id=%s", record_id)
        raise HTTPException(
            status_code=500,
            detail="AI 예측에 실패했습니다.",
        ) from exc

    result = AIAnalysisResult(
        record_id=record_id,
        is_pneumonia=prediction["is_pneumonia"],
        confidence=round(prediction["confidence"] * 100, 2),
        heatmap_url="",
        ai_model=MODEL_NAME,
    )

    try:
        return await ai_analysis_repository.save_result(db, result)
    except SQLAlchemyError as exc:
        await db.rollback()
        logger.exception("예측 결과 저장에 실패했습니다: record_id=%s", record_id)
        raise HTTPException(
            status_code=500,
            detail="예측 결과 저장에 실패했습니다.",
        ) from exc


# ===== 3.2 예측 결과 목록 조회 [C] =====
async def get_analyses(db: AsyncSession, record_id: int) -> list[AIAnalysisResult]:
    await get_record_or_404(db, record_id)

    return await ai_analysis_repository.get_results_by_record_id(
        db, record_id
    )
