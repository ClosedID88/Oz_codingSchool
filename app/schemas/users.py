import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import Department, Gender, Role

# 프론트엔드(static/apis.js)가 이 문구를 찾아서 그대로 띄우므로 글자 하나까지 똑같이 맞춤
PASSWORD_ERROR_MESSAGE = "비밀번호는 대소문자, 특수문자, 숫자를 각 1개씩 포함한 8자리 이상이어야 합니다."
PHONE_PATTERN = re.compile(r"^010\d{8}$")              # 010으로 시작하는 숫자 11자리


# ===== 공통 검증 함수 =====
def check_password(password: str) -> str:              # 설계 1.4: 8자 이상, 대·소문자·숫자·특수문자 각 1개 이상
    if (
        len(password) < 8
        or not re.search(r"[A-Z]", password)           # 대문자
        or not re.search(r"[a-z]", password)           # 소문자
        or not re.search(r"\d", password)              # 숫자
        or not re.search(r"[^A-Za-z0-9\s]", password)  # 특수문자 (공백 제외)
    ):
        raise ValueError(PASSWORD_ERROR_MESSAGE)        # ValueError → FastAPI가 422로 응답
    if len(password.encode("utf-8")) > 72:             # bcrypt가 처리할 수 있는 최대 길이(72바이트)
        raise ValueError("비밀번호가 너무 깁니다. (영문 기준 72자 이하)")
    return password


def check_phone_number(phone_number: str) -> str:      # 설계 1.4: 숫자만 11자리, 010으로 시작
    if not PHONE_PATTERN.match(phone_number):
        raise ValueError("휴대폰 번호는 010으로 시작하는 숫자 11자리여야 합니다.")
    return phone_number


# ===== 요청 =====
class SignupRequest(BaseModel):                        # 3.1 회원가입
    email: EmailStr                                    # 이메일 형식 자동 검사
    password: str
    name: str = Field(min_length=2, max_length=20)     # 이름 2~20자
    department: Department                             # "developer" 등 enum 값만 허용, 다른 값은 422
    gender: Gender                                     # "male" / "female"
    phone_number: str

    _check_password = field_validator("password")(check_password)          # 공통 함수를 이 필드 검사에 연결
    _check_phone = field_validator("phone_number")(check_phone_number)


class RoleUpdateRequest(BaseModel):                    # 3.6 권한 변경
    user_id: int
    new_role: Role                                     # "pending" / "staff" / "admin"


class MeUpdateRequest(BaseModel):                      # 3.8 회원 정보 수정 (Partial)
    department: Department | None = None               # 선택 입력
    phone_number: str | None = None

    @field_validator("phone_number")
    @classmethod
    def _check_phone(cls, value: str | None) -> str | None:
        return value if value is None else check_phone_number(value)   # 입력했을 때만 검사


class PasswordChangeRequest(BaseModel):                # 3.9 비밀번호 변경
    current_password: str                              # 기존 비밀번호는 규칙 검사 없이 일치 여부만 확인
    new_password: str

    _check_password = field_validator("new_password")(check_password)


# ===== 응답 =====
class UserResponse(BaseModel):                         # 3.1 가입 결과, 3.6 권한 변경 결과
    model_config = ConfigDict(from_attributes=True)    # DB 모델(User 객체)을 그대로 넣어도 변환되게 함

    id: int
    email: str
    name: str
    department: Department                             # 응답에는 enum 값("developer")으로 나감
    gender: Gender
    phone_number: str
    role: Role


class UserListItem(BaseModel):                         # 3.5 회원 목록 (요구사항 REQ-USER-004 항목 그대로)
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    department: Department
    gender: Gender
    phone_number: str
    role: Role                                         # 팀 합의: 화면의 권한 선택칸에 필요해서 추가
    is_active: bool


class MeResponse(BaseModel):                           # 3.7 마이페이지, 3.8 수정 결과 (요구사항 REQ-USER-006 항목 그대로)
    model_config = ConfigDict(from_attributes=True)

    id: int                                            # 8일차 추가: 화면(관리자 회원 관리)이 '나'를 찾을 때 씀
    name: str
    email: str
    department: Department
    gender: Gender
    phone_number: str
    role: Role


class TokenResponse(BaseModel):                        # 3.2 로그인, 3.3 재발급
    access_token: str
    token_type: str = "bearer"


class MessageResponse(BaseModel):                      # 3.4 로그아웃, 3.9 비밀번호 변경
    detail: str