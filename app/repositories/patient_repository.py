from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Gender
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.xray_images import XrayImage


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

async def get_patients(
    db: AsyncSession,
    name: str | None,
    gender: Gender | None,
    min_age: int | None,
    max_age: int | None,
) -> list[Patient]:
    stmt = select(Patient)
    if name:
        stmt = stmt.where(Patient.name.contains(name, autoescape=True))
    if gender is not None:
        stmt = stmt.where(Patient.gender == gender)
    if min_age is not None:
        stmt = stmt.where(Patient.age >= min_age)
    if max_age is not None:
        stmt = stmt.where(Patient.age <= max_age)

    result = await db.execute(stmt.order_by(Patient.id))
    return list(result.scalars().all())


# ===== 3.3 환자 상세 조회 [C] =====
async def get_patient_by_id(db: AsyncSession, patient_id: int) -> Patient | None:
    return await db.get(Patient, patient_id)      # 기본키(id)로 환자 조회, 없으면 None


# ===== 3.4 환자 정보 수정 [C] =====
async def save_patient(db: AsyncSession, patient: Patient) -> Patient:
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return patient


# ===== 3.5 환자 삭제 [C] =====
async def get_xray_urls_by_patient_id(db: AsyncSession, patient_id: int) -> list[str]:
    result = await db.execute(
        select(XrayImage.image_url)                                         # X-Ray의 image_url만 꺼냄
        .join(MedicalRecord, XrayImage.record_id == MedicalRecord.id)       # X-Ray → 진료기록 연결
        .where(MedicalRecord.patient_id == patient_id)
    )
    return list(result.scalars().all())


async def delete_patient(db: AsyncSession, patient_id: int) -> None:
    await db.execute(delete(Patient).where(Patient.id == patient_id))
    await db.commit()                                                       # DB에 실제로 반영 → CASCADE로 진료기록 · X-Ray 행도 삭제
