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
from fastapi import HTTPException
from pydantic import BaseModel 

import re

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

# email 형식은 정규표현식을 활용하여 검증해야함. 최대 30자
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


# 각 항목은 필수 입력이 아니며 입력된 항목만 회원 정보 수정에 반영합니다.
class UserUpdateRequest(BaseModel):
    age: int | None = None
    email: str | None = None
    password: str | None = None

class UserResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str


# 모든 항목이 입력되지 않은 경우 400 Bad Request를  응답으로 반환합니다.
@router.patch(                                                 # 부분 수정 = PATCH
        "/users/{user_id}",
        summary = "회원 정보 수정 API",
        response_model=UserResponse)
def patch_user(user_id: int, body: UserUpdateRequest):          # user_id는 경로에서, body는 Request Body에서
    if body.age is None and body.email is None and body.password is None:   # 모든 항목이 입력되지 않았으면
        raise HTTPException(status_code=400, detail="수정할 항목을 1개 이상 입력하세요.")   # 400 Bad Request

    if body.age is not None:                                    # 입력된 항목만 검사
        validate_age(body.age)                                  # 공통 함수: 14세 이상
    if body.email is not None:
        validate_email(body.email)                              # 공통 함수: 30자 이하 + 정규식 형식
    if body.password is not None:
        validate_password(body.password)                        # 공통 함수: 8~20자 + 대·소문자·특수문자

    for stored_user in user_list:                               # 저장된 회원 목록에서
        if stored_user["id"] == user_id:                        # 수정할 회원을 찾으면
            if body.age is not None:                            # 입력된 항목만 반영
                stored_user["age"] = body.age
            if body.email is not None:
                stored_user["email"] = body.email
            if body.password is not None:
                stored_user["password"] = body.password
            return stored_user                                  # response_model이 password를 빼고 응답
    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")   # 해당 회원이 없으면 404

# ===== API 5: 회원 삭제 =====
from fastapi import HTTPException                               # 에러 응답 (팀 방식대로 구역 안에서 import)

@router.delete(
    "/users/{user_id}",
    summary="회원 삭제 API",                                     # Swagger 표시 설명 (1~4번과 통일)
    status_code=204,                                            # 삭제 성공 = 204 No Content
)
def delete_user(user_id: int):                                  # user_id는 Path Parameter로 받음
    for user in user_list:                                      # 회원 목록에서
        if user["id"] == user_id:                               # 삭제할 회원을 찾으면
            user_list.remove(user)                              # 목록에서 제거
            return                                              # 204는 응답 본문이 없으므로 아무것도 반환하지 않음
    raise HTTPException(status_code=404, detail="해당 회원을 찾을 수 없습니다.")   # 못 찾으면 404 (2·4번과 메시지 통일)
