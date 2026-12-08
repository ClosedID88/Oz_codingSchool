import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import XRAY_DIR
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.users import User
from app.models.xray_images import XrayImage
from app.repositories import medical_record_repository


# ===== 3.6 진료기록 등록 [D] =====
async def create_medical_record(
    db: AsyncSession,
    user: User,
    patient_id: int,
    chart_number: str,
    symptoms: str,
    xray_image: UploadFile,
) -> dict:
    # 1. 환자가 있는지 확인 → 없으면 404
    if await db.get(Patient, patient_id) is None:
        raise HTTPException(status_code=404, detail="존재하지 않는 환자입니다.")

    # 2. 차트 넘버 중복 확인 → 있으면 400
    if await medical_record_repository.get_record_by_chart_number(db, chart_number) is not None:
        raise HTTPException(status_code=400, detail="이미 등록된 차트 넘버입니다.")

    # 3. 이미지 파일인지 확인 → 아니면 400
    if not (xray_image.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="이미지 파일만 업로드할 수 있습니다.")

    # 4. 이미지 파일 저장: media/xrays/<랜덤 이름>.<원래 확장자>
    extension = Path(xray_image.filename or "").suffix.lower() or ".png"   # 원래 확장자 (없으면 .png)
    file_name = f"{uuid.uuid4().hex}{extension}"                # 겹치지 않는 랜덤 이름
    file_path = XRAY_DIR / file_name
    file_path.write_bytes(await xray_image.read())              # 업로드된 내용을 파일로 저장

    # 5. 진료기록 + X-Ray 정보 DB 저장
    record = MedicalRecord(patient_id=patient_id, chart_number=chart_number, symptoms=symptoms)
    image_url = f"/media/xrays/{file_name}"                     # 설계 1.6: DB에는 /media/xrays/<파일명>
    xray = XrayImage(
        uploader_id=user.id,                                    # 올린 사람 = 로그인한 사용자
        image_url=image_url,
        shooting_datetime=datetime.now(),                       # 설계 1.6: 등록 시점의 현재 시각
    )
    try:
        record = await medical_record_repository.save_record_with_xray(db, record, xray)
    except Exception:
        await db.rollback()                                     # DB 저장 실패 → 하던 저장을 모두 취소
        file_path.unlink(missing_ok=True)                       # 저장해 둔 이미지 파일도 지움
        raise

    # 6. 응답 (설계 3.6 성공 응답 모양)
    return {
        "id": record.id,
        "patient_id": record.patient_id,
        "chart_number": record.chart_number,
        "symptoms": record.symptoms,
        "xray_image_url": image_url,
        "created_at": record.created_at,
    }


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