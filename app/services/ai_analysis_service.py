from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import XRAY_DIR
from app.repositories import ai_analysis_repository, medical_record_repository
from worker.model import MODEL_NAME, predict          # 서버 시작 시 모델이 메모리에 올라감 (worker/model.py)


# ===== 공통 (뼈대) =====
def xray_url_to_path(image_url: str) -> Path:
    """DB에 저장된 X-Ray 주소(/media/xrays/파일명)를 실제 파일 경로(media/xrays/파일명)로 바꿈"""
    file_name = Path(image_url).name                  # "/media/xrays/abc.png" → "abc.png"
    return XRAY_DIR / file_name


# ===== 3.1 폐렴 예측 실행 [B] =====
async def predict_pneumonia(db: AsyncSession, record_id: int):
    # TODO(B): 설계 문서 3.1 순서대로 작성
    #   (회의 결정 12/8: 성공은 신규·기존 모두 200, 응답은 AIAnalysisResponse 1개)
    #   1. 진료기록 + X-Ray 주소 가져오기 → medical_record_repository.get_medical_record_with_xray(db, record_id)
    #      None 이면 404 "존재하지 않는 진료기록입니다."
    #   2. 같은 진료기록 + 같은 모델(MODEL_NAME) 결과가 있으면 → 그대로 반환 (AI 안 돌림)
    #   3. X-Ray 주소가 None 이면 400 "등록된 X-ray 이미지가 없습니다."
    #   4. xray_url_to_path(주소) 로 파일 경로 → 파일이 없으면 404 "X-ray 이미지 파일을 찾을 수 없습니다."
    #   5. predict(경로) → 실패하면 500 "AI 예측에 실패했습니다." (사진을 못 열면 500 "이미지 처리에 실패했습니다.")
    #   6. confidence 0~1 을 ×100, 소수 둘째 자리 / heatmap_url 은 "" (히트맵 생략)
    #   7. 저장 → 실패하면 rollback 후 500 "예측 결과 저장에 실패했습니다." → 반환
    raise HTTPException(status_code=501, detail="아직 구현 전입니다. (3.1 [B])")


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
