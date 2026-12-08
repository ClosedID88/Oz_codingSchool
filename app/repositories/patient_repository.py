# ===== 3.1 환자 등록 [A] =====
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.schemas.patients import PatientCreate


async def create_patient(db: AsyncSession, data: PatientCreate) -> Patient:
    patient = Patient(
        name=data.name,
        age=data.age,
        gender=data.gender,
        phone=data.phone_number,
    )

    db.add(patient)
    await db.commit()
    await db.refresh(patient)

    return patient

# ===== 3.2 환자 목록 조회 [B] =====


# ===== 3.3 환자 상세 조회 [C] =====


# ===== 3.4 환자 정보 수정 [C] =====


# ===== 3.5 환자 삭제 [C] =====