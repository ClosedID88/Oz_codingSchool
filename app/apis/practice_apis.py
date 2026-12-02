from fastapi import APIRouter                                   # 라우터 클래스

router = APIRouter(prefix="/practice_api", tags=["practice"])   # 모든 경로 앞에 /practice_api, Swagger에서 practice 그룹

user_list = [                                                   # 기본 회원 데이터
	{
		"id": 1,
		"name": "홍길동",
		"age": 24,
		"email": "gildong24@example.com",
		"password": "Password1234!!"
	},
	{
		"id": 2,
		"name": "장문복",
		"age": 21,
		"email": "moonluck12@example.com",
		"password": "Check1321!"
	},
	{
		"id": 3,
		"name": "임우진",
		"age": 31,
		"email": "limousine33@example.com",
		"password": "lwsPAssword12@"
	}
]

# ===== API 1: 회원 목록 조회 =====
from pydantic import BaseModel


# 응답 데이터에서 비밀번호 노출 방지
class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str


@router.get(
    "/users",
    summary="회원 목록 조회 API",
    response_model=list[UserResponse]
)
async def get_users():
    return user_list

# ===== API 2: 회원 단건 조회 =====

from fastapi import HTTPException, status

@router.get("/users/{user_id}", summary="회원 단건 조회 API")
def get_user(user_id: int):
    for user in user_list:
        if user["id"] == user_id:
            return {
                "id":user["id"],
                "name": user["name"],
                "age": user["age"],
                "email": user["email"],                
			}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 회원을 찾을 수 없습니다.",
		)

# ===== API 3: 회원 추가 =====
import re
from pydantic import BaseModel, Field, field_validator
from fastapi import HTTPException


# 비밀번호 길이 및 대소문자, 특수문자 포함 여부 검증
def validate_password(password: str):
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="비밀번호는 8자 이상으로 입력하세요.")
    if len(password) > 20:
        raise HTTPException(status_code=400, detail="비밀번호는 20자 이하로 입력하세요.")
    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=400, detail="비밀번호는 대문자가 1개 이상 필요합니다.")
    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=400, detail="비밀번호는 소문자가 1개 이상 필요합니다.")
    if not re.search(r"[^A-Za-z0-9\s]", password):
        raise HTTPException(status_code=400, detail="비밀번호는 특수문자가 1개 이상 필요합니다.")


EMAIL_REGEX = (
    r"^"                    # 시작
    r"[A-Za-z0-9._%+-]+"    # 아이디
    r"@"                    # @
    r"[A-Za-z0-9.-]+"       # 도메인
    r"\."                   # .
    r"[A-Za-z]{2,}"         # 영어 2글자 이상
    r"$"                    # 끝
)


# 이메일 길이 및 형식 검증
def validate_email(email: str):
    if len(email) > 30:
        raise HTTPException(status_code=400, detail="이메일은 30자 이하로 입력하세요.")
    if not re.fullmatch(EMAIL_REGEX, email):
        raise HTTPException(status_code=400, detail="올바른 이메일 형식이 아닙니다.")


# 이메일 중복 검사
def check_email_duplicate(email: str):
    for user in user_list:
        if user["email"] == email:
            raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")


# 나이 검증
def validate_age(age: int):
    if age < 14:
        raise HTTPException(status_code=400, detail="나이는 14세 이상이어야 합니다.")
    


# 이름 길이 검증
def validate_name(name: str):
    if len(name) < 2:
        raise HTTPException(status_code=400, detail="이름은 2자 이상으로 입력하세요.")
    if len(name) > 10:
        raise HTTPException(status_code=400, detail="이름은 10자 이하로 입력하세요.")


# 회원 등록 시 입력받을 데이터 구조
class UserCreate(BaseModel):
    name: str
    age: int
    email: str
    password: str


# 응답 데이터에서 비밀번호 노출 방지
class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str


# 회원 삭제 후에도 기존 ID가 재사용되지 않도록 별도 카운터 관리
next_user_id = max(
    (existing_user["id"] for existing_user in user_list),
    default=0
) + 1


@router.post(
    "/users",
    summary="회원 추가 API",
    response_model=UserResponse,
    status_code=201
)
def create_user_handler(user: UserCreate):
    global next_user_id

    # 입력값 유효성 검사
    validate_name(user.name)
    validate_age(user.age)
    validate_email(user.email)
    validate_password(user.password)

    # 기존 회원과 이메일이 중복되는 경우 등록 제한
    check_email_duplicate(user.email)

    # 신규 회원 정보 생성 및 등록
    new_user = user.model_dump()
    new_user["id"] = next_user_id
    user_list.append(new_user)
    next_user_id += 1

    return new_user


# ===== API 4: 회원 수정 =====


# ===== API 5: 회원 삭제 =====