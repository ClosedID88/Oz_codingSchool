from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.dependencies import CurrentUser, DbSession
from app.core.security import delete_refresh_cookie, set_refresh_cookie
from app.schemas.users import (
    MeResponse,
    MeUpdateRequest,
    MessageResponse,
    PasswordChangeRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
)
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])             # main.py에서 /api/v1이 앞에 붙음 → /api/v1/users


# 3.1 회원가입 [A]
@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def signup(data: SignupRequest, db: DbSession):           # data: JSON 본문, 형식이 틀리면 자동 422
    return await user_service.signup(db, data)                  # User 객체를 돌려주면 UserResponse 항목만 골라서 응답


# 3.2 로그인 [B]
@router.post("/login", response_model=TokenResponse)
async def login(
    response: Response,                                         # 쿠키를 붙일 응답 객체
    form: Annotated[OAuth2PasswordRequestForm, Depends()],      # form 데이터 username(=이메일), password
    db: DbSession,
):
    access_token, refresh_token = await user_service.login(db, form.username, form.password)
    set_refresh_cookie(response, refresh_token)                 # 리프레시 토큰은 HttpOnly 쿠키로
    return TokenResponse(access_token=access_token)             # 액세스 토큰은 본문으로


# 3.3 토큰 재발급 [B]
@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    db: DbSession,
    refresh_token: Annotated[str | None, Cookie()] = None,      # 쿠키 refresh_token 값, 없으면 None
):
    access_token = await user_service.refresh_access_token(db, refresh_token)
    return TokenResponse(access_token=access_token)


# 3.4 로그아웃 [B]
@router.post("/logout", response_model=MessageResponse)
async def logout(response: Response, user: CurrentUser):        # user: 로그인 확인용 (토큰 없으면 401)
    delete_refresh_cookie(response)                             # 쿠키 삭제
    return MessageResponse(detail="로그아웃되었습니다.")


# 3.7 마이페이지 조회 [D]
@router.get("/me", response_model=MeResponse)
async def get_me(user: CurrentUser):
    return user                                                 # 로그인 회원을 그대로 반환 → MeResponse 항목만 응답


# 3.8 회원 정보 수정 [D]
@router.patch("/me", response_model=MeResponse)
async def update_me(data: MeUpdateRequest, user: CurrentUser, db: DbSession):
    return await user_service.update_me(db, user, data)


# 3.9 비밀번호 변경 [A]
@router.patch("/me/password", response_model=MessageResponse)
async def change_password(data: PasswordChangeRequest, user: CurrentUser, db: DbSession):
    await user_service.change_password(db, user, data)
    return MessageResponse(detail="비밀번호가 변경되었습니다.")


# 3.10 회원 탈퇴 [D]
@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def withdraw(response: Response, user: CurrentUser, db: DbSession):
    await user_service.withdraw(db, user)
    delete_refresh_cookie(response)                             # 탈퇴하면 쿠키도 삭제
    # 204는 본문이 없으므로 return 값 없음