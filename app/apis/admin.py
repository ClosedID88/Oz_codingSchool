from fastapi import APIRouter

from app.core.dependencies import AdminUser, DbSession
from app.models.enums import Department
from app.schemas.users import RoleUpdateRequest, UserListItem, UserResponse
from app.services import user_service

router = APIRouter(prefix="/admin", tags=["admin"])             # → /api/v1/admin


# 3.5 회원 목록 조회 [C]
@router.get("/users", response_model=list[UserListItem])        # 여러 명이라 list로 감쌈
async def get_users(
    admin: AdminUser,                                           # 관리자가 아니면 403
    db: DbSession,
    query: str | None = None,                                   # ?query=홍길동 (이름·이메일 검색)
    department: Department | None = None,                       # ?department=developer (없는 값이면 422)
):
    return await user_service.get_users(db, query, department)


# 3.6 회원 권한 변경 [C]
@router.patch("/users/role", response_model=UserResponse)
async def update_role(data: RoleUpdateRequest, admin: AdminUser, db: DbSession):
      return await user_service.update_role(db, data, admin)    # 본인 권한 변경을 막으려고 admin도 넘김