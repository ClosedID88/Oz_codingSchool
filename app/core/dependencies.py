from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.databases import async_get_db
from app.core.security import decode_access_token
from app.models.enums import Role, Department
from app.models.users import User

# Authorization: Bearer <토큰> 헤더에서 토큰을 꺼내 줌
# tokenUrl: Swagger의 Authorize 버튼이 로그인할 때 쓰는 주소
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")

DbSession = Annotated[AsyncSession, Depends(async_get_db)]   # API 매개변수에 db: DbSession 이라고 쓰면 DB 세션이 들어옴


async def get_current_user(
    db: DbSession,
    token: Annotated[str, Depends(oauth2_scheme)],      # 헤더에 토큰이 없으면 여기서 자동으로 401
) -> User:
    user_id = decode_access_token(token)                # 토큰 검증 → user_id (만료·위조면 401)
    user = await db.get(User, user_id)                  # 기본키(id)로 회원 조회
    if user is None:                                    # 탈퇴 등으로 회원이 없으면
        raise HTTPException(status_code=401, detail="존재하지 않는 회원입니다.")
    if not user.is_active:                              # 비활성 계정이면
        raise HTTPException(status_code=403, detail="비활성화된 계정입니다.")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]     # 로그인 사용자가 필요한 API에서 me: CurrentUser


async def get_admin_user(user: CurrentUser) -> User:
    if user.role != Role.ADMIN:                         # 관리자가 아니면
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user


AdminUser = Annotated[User, Depends(get_admin_user)]         # 관리자만 쓰는 API에서 admin: AdminUser


async def get_staff_user(user: CurrentUser) -> User:            # 로그인 확인(CurrentUser)을 먼저 거친 회원을 받음
    if user.role not in (Role.STAFF, Role.ADMIN):               # 승인된 회원(staff, admin)이 아니면 (= pending)
        raise HTTPException(status_code=403, detail="승인된 사용자만 이용할 수 있습니다.")
    return user


StaffUser = Annotated[User, Depends(get_staff_user)]            # 조회 · 수정 · 삭제 API 6개에서 user: StaffUser 로 사용


async def get_medical_user(user: StaffUser) -> User:            # StaffUser(로그인 + 승인 확인)를 먼저 거친 회원을 받음
    if user.department != Department.MEDICAL:                   # 부서가 의료 실무진(medical team)이 아니면
        raise HTTPException(status_code=403, detail="의료진만 이용할 수 있습니다.")
    return user


MedicalUser = Annotated[User, Depends(get_medical_user)]        # 환자 등록 · 진료기록 등록 API 2개에서 user: MedicalUser 로 사용