from datetime import datetime

from pydantic import BaseModel


# ===== 3.6 진료기록 등록 [D] =====
class MedicalRecordCreateResponse(BaseModel):
    id: int                     # 진료기록 ID
    patient_id: int             # 환자 ID
    chart_number: str           # 차트 넘버
    symptoms: str               # 증상
    xray_image_url: str         # X-Ray 이미지 주소 (/media/xrays/<파일명>), 3.8 상세 조회와 같은 이름
    created_at: datetime        # 등록 일시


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

class MedicalRecordDetailResponse(BaseModel):
    id: int
    patient_id: int
    chart_number: str
    symptoms: str
    xray_image_url: str | None
    created_at: datetime
    updated_at: datetime