# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.models.medical_record import MedicalRecord


async def get_patient_by_id(db: AsyncSession, patient_id: int) -> Patient | None:
    return await db.get(Patient, patient_id)


async def get_medical_records_by_patient_id(
    db: AsyncSession, patient_id: int
) -> list[MedicalRecord]:
    result = await db.execute(
        select(MedicalRecord)
        .where(MedicalRecord.patient_id == patient_id)
        .order_by(MedicalRecord.id.asc())
    )

    return list(result.scalars().all())

# ===== 3.8 진료기록 상세 조회 [B] =====