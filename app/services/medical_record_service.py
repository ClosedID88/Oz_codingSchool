# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories import medical_record_repository
from app.schemas.medical_records import MedicalRecordListResponse


async def get_medical_records_by_patient_id(
    db: AsyncSession, patient_id: int
) -> list[MedicalRecordListResponse]:

    patient = await medical_record_repository.get_patient_by_id(db, patient_id)

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="존재하지 않는 환자입니다.",
        )

    records = await medical_record_repository.get_medical_records_by_patient_id(
        db, patient_id
    )

    response = []

    for record in records:
        symptoms = record.symptoms

        if len(symptoms) > 100:
            symptoms = symptoms[:100] + "..."

        response.append(
            MedicalRecordListResponse(
                id=record.id,
                chart_number=record.chart_number,
                symptoms=symptoms,
                created_at=record.created_at,
            )
        )

    return response

# ===== 3.8 진료기록 상세 조회 [B] =====