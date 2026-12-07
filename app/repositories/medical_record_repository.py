from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.medical_record import MedicalRecord
from app.models.xray_images import XrayImage


# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====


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