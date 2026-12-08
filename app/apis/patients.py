from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import DbSession, get_staff_user
from app.models.enums import Gender
from app.schemas.patients import PatientResponse
from app.services import patient_service

from app.core.dependencies import DbSession, StaffUser   # DB 세션, 권한 확인 (뼈대)
from app.schemas.patients import PatientDetailResponse, PatientResponse, PatientUpdateRequest   # 상세 조회 응답 양식
from app.services import patient_service                 # 환자 처리 로직


router = APIRouter(prefix="/patients", tags=["patients"])   # main.py에서 /api/v1이 앞에 붙음 → /api/v1/patients
                                                             # tags: Swagger에서 API를 묶어 보여 줄 그룹 이름


# ===== 3.1 환자 등록 [A] =====
from app.core.dependencies import DbSession, MedicalUser
from app.schemas.patients import PatientCreate, PatientResponse
from app.services import patient_service


@router.post("", response_model=PatientResponse, status_code=201)
async def create_patient(
    data: PatientCreate,
    db: DbSession,
    current_user: MedicalUser,
):
    return await patient_service.create_patient(db, data)

# ===== 3.2 환자 목록 조회 [B] =====

@router.get(
    "",
    response_model=list[PatientResponse],
    dependencies=[Depends(get_staff_user)],
)
async def get_patients(
    db: DbSession,
    name: str | None = None,
    gender: Gender | None = None,
    min_age: Annotated[int | None, Query(ge=0, le=150)] = None,
    max_age: Annotated[int | None, Query(ge=0, le=150)] = None,
):
    return await patient_service.get_patients(db, name, gender, min_age, max_age)


# ===== 3.3 환자 상세 조회 [C] =====
@router.get("/{patient_id}", response_model=PatientDetailResponse)   # GET /api/v1/patients/{patient_id}
async def get_patient(patient_id: int, db: DbSession, user: StaffUser):
    return await patient_service.get_patient(db, patient_id)         # 환자 객체 → PatientDetailResponse 4개 항목만 응답


# ===== 3.4 환자 정보 수정 [C] =====
@router.patch("/{patient_id}", response_model=PatientResponse)   # PATCH /api/v1/patients/{patient_id}
async def update_patient(patient_id: int, data: PatientUpdateRequest, db: DbSession, user: StaffUser):
    return await patient_service.update_patient(db, patient_id, data)   # 공통 응답


# ===== 3.5 환자 삭제 [C] =====
@router.delete("/{patient_id}", status_code=204)          # DELETE /api/v1/patients/{patient_id}, 성공하면 204
async def delete_patient(patient_id: int, db: DbSession, user: StaffUser):
    await patient_service.delete_patient(db, patient_id)  # 돌려줄 값이 없음 → 응답 본문 없음
