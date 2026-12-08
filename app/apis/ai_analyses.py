from fastapi import APIRouter

from app.core.dependencies import DbSession, StaffUser   # StaffUser: 로그인 + 승인된 사용자(의료·개발·연구 모두)
from app.services import ai_analysis_service

router = APIRouter(prefix="/medical-records", tags=["ai-analyses"])   # main.py에서 /api/v1이 앞에 붙음


# ===== 3.1 폐렴 예측 실행 [B] =====          # POST /api/v1/medical-records/{record_id}/predict
@router.post("/{record_id}/predict")            # TODO(B): status_code, response_model(C가 만든 응답 스키마) 추가
async def predict_pneumonia(record_id: int, user: StaffUser, db: DbSession):
    return await ai_analysis_service.predict_pneumonia(db, record_id)


# ===== 3.2 예측 결과 목록 조회 [C] =====       # GET /api/v1/medical-records/{record_id}/analyses
from app.schemas.ai_analyses import AIAnalysisResponse

@router.get(
    "/{record_id}/analyses",
    response_model=list[AIAnalysisResponse],
    status_code=200,
)
async def get_analyses(record_id: int, user: StaffUser, db: DbSession):            
    return await ai_analysis_service.get_analyses(db, record_id)
