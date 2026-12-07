from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Gender
from app.models.patient import Patient
from app.repositories import patient_repository


# ===== 3.1 환자 등록 [A] =====


# ===== 3.2 환자 목록 조회 [B] =====

async def get_patients(
    db: AsyncSession,
    name: str | None,
    gender: Gender | None,
    min_age: int | None,
    max_age: int | None,
) -> list[Patient]:
    return await patient_repository.get_patients(db, name, gender, min_age, max_age)


# ===== 3.3 환자 상세 조회 [C] =====


# ===== 3.4 환자 정보 수정 [C] =====


# ===== 3.5 환자 삭제 [C] =====