from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.medical_record import MedicalRecord
from app.models.xray_images import XrayImage


# ===== 3.6 진료기록 등록 [D] =====
async def get_record_by_chart_number(db: AsyncSession, chart_number: str) -> MedicalRecord | None:
    result = await db.execute(select(MedicalRecord).where(MedicalRecord.chart_number == chart_number))
    return result.scalar_one_or_none()                          # chart_number는 unique라 0개 또는 1개


async def save_record_with_xray(db: AsyncSession, record: MedicalRecord, xray: XrayImage) -> MedicalRecord:
    db.add(record)
    await db.flush()                                            # 진료기록 id를 먼저 받아 옴 (아직 저장 확정 전)
    xray.record_id = record.id                                  # X-Ray를 방금 만든 진료기록에 연결
    db.add(xray)
    await db.flush()                                            # X-Ray도 DB에 보내 둠 (아직 저장 확정 전)
    await db.refresh(record)                                    # DB가 채운 created_at 등을 다시 읽어 옴 (확정 전에 먼저)
    await db.commit()                                           # 마지막에 진료기록 + X-Ray를 한 번에 저장 확정
    return record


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

async def get_medical_record_with_xray(
    db: AsyncSession,
    record_id: int,
) -> tuple[MedicalRecord, str | None] | None:
    stmt = (
        select(MedicalRecord, XrayImage.image_url)
        .outerjoin(XrayImage, XrayImage.record_id == MedicalRecord.id)
        .where(MedicalRecord.id == record_id)
        .order_by(XrayImage.id)
        .limit(1)
    )
    result = await db.execute(stmt)
    row = result.first()
    if row is None:
        return None
    return row[0], row[1]