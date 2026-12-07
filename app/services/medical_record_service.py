from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import medical_record_repository


# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====


# ===== 3.8 진료기록 상세 조회 [B] =====

async def get_medical_record(db: AsyncSession, record_id: int) -> dict[str, object]:
    result = await medical_record_repository.get_medical_record_with_xray(db, record_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="존재하지 않는 진료기록입니다.",
        )

    record, xray_image_url = result
    return {
        "id": record.id,
        "patient_id": record.patient_id,
        "chart_number": record.chart_number,
        "symptoms": record.symptoms,
        "xray_image_url": xray_image_url,
        "created_at": record.created_at,
        "updated_at": record.updated_at,
    }