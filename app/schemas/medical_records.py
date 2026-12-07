from datetime import datetime

from pydantic import BaseModel


# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====


# ===== 3.8 진료기록 상세 조회 [B] =====

class MedicalRecordDetailResponse(BaseModel):
    id: int
    patient_id: int
    chart_number: str
    symptoms: str
    xray_image_url: str | None
    created_at: datetime
    updated_at: datetime