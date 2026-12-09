from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from app.core.dependencies import DbSession, MedicalUser, StaffUser   # DB 세션, 권한 확인 (뼈대)
from app.schemas.medical_records import (                              # 진료기록 응답 양식
    MedicalRecordCreateResponse,
    MedicalRecordDetailResponse,
    MedicalRecordListResponse,
)
from app.services import medical_record_service                        # 진료기록 처리 로직


router = APIRouter(tags=["medical-records"])   # prefix 없음: 경로가 /medical-records 와 /patients/{id}/medical-records 두 종류라서
                                               # 각 API 함수에 전체 경로를 직접 씀


# ===== 3.6 진료기록 등록 [D] =====          # POST /medical-records
@router.post("/medical-records", status_code=201, response_model=MedicalRecordCreateResponse)
async def create_medical_record(
    user: MedicalUser,                                                          # 로그인 + staff·admin + medical team (아니면 401/403)
    db: DbSession,
    patient_id: Annotated[int, Form()],                                         # 환자 ID
    chart_number: Annotated[str, Form(min_length=1, max_length=50)],            # 차트 넘버 1~50자 (어기면 422)
    symptoms: Annotated[str, Form(min_length=1)],                               # 증상 (빈 값이면 422)
    xray_image: Annotated[UploadFile, File()],                                  # X-Ray 이미지 파일
):
    # Form 필드를 하나씩 받음 (Pydantic 모델로 묶고 파일을 따로 받으면 422 오류, 설계 3.6 비고)
    return await medical_record_service.create_medical_record(
        db, user, patient_id, chart_number, symptoms, xray_image
    )


# ===== 3.7 진료기록 목록 조회 [A] =====      # GET /patients/{patient_id}/medical-records
@router.get(
    "/patients/{patient_id}/medical-records",
    response_model=list[MedicalRecordListResponse],
    status_code=200,
)
async def get_medical_records_by_patient_id(
    patient_id: int,
    db: DbSession,
    user: StaffUser,
):
    return await medical_record_service.get_medical_records_by_patient_id(
        db, patient_id
    )


# ===== 3.8 진료기록 상세 조회 [B] =====      # GET /medical-records/{record_id}
@router.get("/medical-records/{record_id}", response_model=MedicalRecordDetailResponse)
async def get_medical_record(
    record_id: int,
    db: DbSession,
    user: StaffUser,
):
    return await medical_record_service.get_medical_record(db, record_id)