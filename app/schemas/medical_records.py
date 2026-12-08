# ===== 3.6 진료기록 등록 [D] =====


# ===== 3.7 진료기록 목록 조회 [A] =====
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MedicalRecordListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    chart_number: str
    symptoms: str
    created_at: datetime

# ===== 3.8 진료기록 상세 조회 [B] =====