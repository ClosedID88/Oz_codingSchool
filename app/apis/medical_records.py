from fastapi import APIRouter, Depends

from app.core.dependencies import DbSession, get_staff_user
from app.schemas.medical_records import MedicalRecordDetailResponse
from app.services import medical_record_service

router = APIRouter(tags=["medical-records"])   # prefix 없음: 경로가 /medical-records 와 /patients/{id}/medical-records 두 종류라서
                                               # 각 API 함수에 전체 경로를 직접 씀


# ===== 3.6 진료기록 등록 [D] =====          # POST /medical-records


# ===== 3.7 진료기록 목록 조회 [A] =====      # GET /patients/{patient_id}/medical-records


# ===== 3.8 진료기록 상세 조회 [B] =====      # GET /medical-records/{record_id}

@router.get(
    "/medical-records/{record_id}",
    response_model=MedicalRecordDetailResponse,
    dependencies=[Depends(get_staff_user)],
)
async def get_medical_record(
    record_id: int,
    db: DbSession,
):
    return await medical_record_service.get_medical_record(db, record_id)      # GET /medical-records/{record_id}