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


# ===== API 4: 회원 수정 =====


# ===== API 5: 회원 삭제 =====