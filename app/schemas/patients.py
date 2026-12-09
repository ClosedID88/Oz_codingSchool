from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator   # field_validator 추가 (값 검사 도구)

from app.models.enums import Gender
from app.schemas.users import check_phone_number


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
    phone_number: str

    @field_validator("phone_number")
    @classmethod
    def _check_phone(cls, value):
        return check_phone_number(value)                                # 3.4와 같은 연락처 검사 (5일차 공통 함수)

# ===== 3.2 환자 목록 조회 [B] =====
# 응답은 공동 PatientResponse 사용, 검색 조건은 쿼리 파라미터라 별도 스키마 없음

# ===== 3.3 환자 상세 조회 [C] =====
class PatientDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    gender: Gender
    phone_number: str = Field(validation_alias="phone")
    age: int


# ===== 3.4 환자 정보 수정 [C] =====
class PatientUpdateRequest(BaseModel):                                 # 환자 수정 요청 양식
    name: str | None = Field(default=None, min_length=2, max_length=30)   # 보내지 않아도 됨, 보내면 2~30자
    phone_number: str | None = None                                    # 보내지 않아도 됨

    @field_validator("name", "phone_number", mode="before")            # 다른 검사보다 먼저 실행
    @classmethod
    def _empty_to_none(cls, value):
        return None if value == "" else value                          # 빈칸("")이면 "안 보낸 것"으로 바꿈 → 수정하지 않음

    @field_validator("phone_number")                                   # 빈칸 처리 다음에 실행
    @classmethod
    def _check_phone(cls, value):
        return value if value is None else check_phone_number(value)  # 보냈을 때만 형식 검사 (숫자 11자리, 010 시작)
