# ===== 3.1 환자 등록 [A] =====
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.schemas.patients import PatientCreate
from app.repositories import patient_repository


async def create_patient(db: AsyncSession, data: PatientCreate) -> Patient:
    return await patient_repository.create_patient(db, data)

# ===== 3.2 환자 목록 조회 [B] =====


# ===== 3.3 환자 상세 조회 [C] =====


# ===== 3.4 환자 정보 수정 [C] =====


# ===== 3.5 환자 삭제 [C] =====