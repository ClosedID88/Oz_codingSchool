from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import DbSession, get_staff_user
from app.models.enums import Gender
from app.schemas.patients import PatientResponse
from app.services import patient_service

router = APIRouter(prefix="/patients", tags=["patients"])   # main.py에서 /api/v1이 앞에 붙음 → /api/v1/patients
                                                             # tags: Swagger에서 API를 묶어 보여 줄 그룹 이름


# ===== 3.1 환자 등록 [A] =====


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


# ===== 3.4 환자 정보 수정 [C] =====


# ===== 3.5 환자 삭제 [C] =====