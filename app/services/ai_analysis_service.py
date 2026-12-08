import logging
from pathlib import Path

from fastapi import HTTPException, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import XRAY_DIR
from app.models.ai_analysis_results import AIAnalysisResult
from app.repositories import ai_analysis_repository, medical_record_repository
from worker.model import MODEL_NAME, predict          # 서버 시작 시 모델이 메모리에 올라감 (worker/model.py)

logger = logging.getLogger(__name__)


# ===== 공통 (뼈대) =====
def xray_url_to_path(image_url: str) -> Path:
    """DB에 저장된 X-Ray 주소(/media/xrays/파일명)를 실제 파일 경로(media/xrays/파일명)로 바꿈"""
    file_name = Path(image_url).name                  # "/media/xrays/abc.png" → "abc.png"
    return XRAY_DIR / file_name


# ===== 3.1 폐렴 예측 실행 [B] =====
async def predict_pneumonia(
    db: AsyncSession,
    record_id: int,
) -> AIAnalysisResult:
    record_data = await medical_record_repository.get_medical_record_with_xray(
        db, record_id
    )
    if record_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="존재하지 않는 진료기록입니다.",
        )

    _, xray_image_url = record_data

    existing_result = await ai_analysis_repository.get_result_by_record_and_model(
        db,
        record_id,
        MODEL_NAME,
    )
    if existing_result is not None:
        return existing_result

    if xray_image_url is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="등록된 X-ray 이미지가 없습니다.",
        )

    image_path = xray_url_to_path(xray_image_url)
    if not image_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="X-ray 이미지 파일을 찾을 수 없습니다.",
        )

    try:
        with Image.open(image_path) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        logger.exception("X-Ray 이미지 처리에 실패했습니다: %s", image_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="이미지 처리에 실패했습니다.",
        ) from exc

    try:
        prediction = predict(image_path)
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        logger.exception("X-Ray 이미지 처리에 실패했습니다: %s", image_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="이미지 처리에 실패했습니다.",
        ) from exc
    except RuntimeError as exc:
        logger.exception("AI 예측에 실패했습니다: record_id=%s", record_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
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
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="예측 결과 저장에 실패했습니다.",
        ) from exc


# ===== 3.2 예측 결과 목록 조회 [C] =====
from app.models.ai_analysis_results import AIAnalysisResult

async def get_analyses(db: AsyncSession, record_id: int) -> list[AIAnalysisResult]:
    result = await medical_record_repository.get_medical_record_with_xray(
        db, record_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="존재하지 않는 진료기록입니다.",
        )

    return await ai_analysis_repository.get_results_by_record_id(
        db, record_id
    )
