from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Gender


# ===== 공동 (뼈대) =====

class PatientResponse(BaseModel):                           # 환자 응답 양식 (1.6: 목록 · 등록 · 수정에서 공동 사용, 수정 금지)
    model_config = ConfigDict(from_attributes=True)         # DB에서 꺼낸 Patient 객체를 그대로 넣어도 값을 읽어 옴

    id: int                                                 # 환자 고유 ID
    name: str                                               # 이름
    age: int                                                # 나이
    gender: Gender                                          # 성별 → 응답은 "male" / "female"
    phone_number: str = Field(validation_alias="phone")     # DB의 phone 값을 읽어서 phone_number 이름으로 응답 (1.3)
    created_at: datetime                                    # 생성일시
    updated_at: datetime                                    # 수정일시


# ===== 3.1 환자 등록 [A] =====

class PatientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=30)
    age: int = Field(ge=0, le=150)
    gender: Gender
    phone_number: str = Field(pattern=r"^010[0-9]{8}$")

# ===== 3.2 환자 목록 조회 [B] =====


# ===== 3.3 환자 상세 조회 [C] =====


# ===== 3.4 환자 정보 수정 [C] =====