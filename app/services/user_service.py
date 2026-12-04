from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security                                  # hash_password, verify_password, 토큰 함수
from app.models.enums import Department, Role
from app.models.users import User
from app.repositories import user_repository                    # get_user_by_email 등 DB 함수
from app.schemas.users import (
    MeUpdateRequest,
    PasswordChangeRequest,
    RoleUpdateRequest,
    SignupRequest,
)


def not_implemented() -> None:                                  # 구현 전 함수에서 호출 → 구현하면 이 줄은 지우기
    raise HTTPException(status_code=501, detail="아직 구현되지 않았습니다.")


# ===== TODO [A] 회원가입 (REQ-USER-001, 설계 3.1) =====
async def signup(db: AsyncSession, data: SignupRequest) -> User:
    # 1. 이메일 중복 → 400 (user_repository.get_user_by_email)
    # 2. 휴대폰 번호 중복 → 400 (user_repository.get_user_by_phone_number)
    # 3. User 생성: 비밀번호는 security.hash_password로 암호화, role=Role.PENDING
    # 4. user_repository.save_user로 저장 후 반환
    not_implemented()


# ===== TODO [B] 로그인 (REQ-USER-002, 설계 3.2) =====
async def login(db: AsyncSession, email: str, password: str) -> tuple[str, str]:
    # 1. 이메일로 회원 조회, 없거나 비밀번호 불일치(security.verify_password) → 401
    # 2. is_active가 False → 403
    # 3. (액세스 토큰, 리프레시 토큰) 반환 (security.create_access_token, create_refresh_token)
    #    쿠키 저장은 router에서 함
    not_implemented()


# ===== TODO [B] 토큰 재발급 (NFR-USER-001, 설계 3.3) =====
async def refresh_access_token(db: AsyncSession, refresh_token: str | None) -> str:
    # 1. 쿠키가 없으면(None) → 401
    # 2. security.decode_refresh_token으로 user_id 꺼내기 (만료·위조면 자동 401)
    # 3. 회원이 없거나 비활성이면 → 401
    # 4. 새 액세스 토큰 반환
    not_implemented()


# ===== [C] 회원 목록 조회 (REQ-USER-004, 설계 3.5) =====
async def get_users(db: AsyncSession, query: str | None, department: Department | None) -> list[User]:
    return await user_repository.get_users(db, query, department)   # 검색·필터는 repository에서 처리


# ===== [C] 회원 권한 변경 (REQ-USER-005, 설계 3.6) =====
async def update_role(db: AsyncSession, data: RoleUpdateRequest, admin: User) -> User:
    if data.user_id == admin.id:                                # 1. 관리자 본인 권한은 못 바꿈 → 400
        raise HTTPException(status_code=400, detail="본인의 권한은 변경할 수 없습니다.")
    user = await user_repository.get_user_by_id(db, data.user_id)   # 2. 바꿀 회원 찾기
    if user is None:                                            #    없으면 → 404
        raise HTTPException(status_code=404, detail="존재하지 않는 사용자입니다.")
    user.role = data.new_role                                   # 3. 권한 바꾸기
    return await user_repository.save_user(db, user)            # 4. DB에 저장 후 반환



# ===== TODO [D] 회원 정보 수정 (REQ-USER-007, 설계 3.8) =====
async def update_me(db: AsyncSession, user: User, data: MeUpdateRequest) -> User:
    # 1. 입력한 값만 바꾸기 (None이면 그대로 둠)
    # 2. 휴대폰 번호를 바꿀 때, 다른 회원이 쓰는 번호면 → 400
    # 3. save_user로 저장 후 반환
    not_implemented()


# ===== TODO [A] 비밀번호 변경 (REQ-USER-008, 설계 3.9) =====
async def change_password(db: AsyncSession, user: User, data: PasswordChangeRequest) -> None:
    # 1. current_password가 기존 비밀번호와 다르면 → 400
    # 2. new_password를 암호화해서 저장
    not_implemented()


# ===== TODO [D] 회원 탈퇴 (REQ-USER-009, 설계 3.10) =====
async def withdraw(db: AsyncSession, user: User) -> None:
    # 1. user_repository.delete_user 호출 (repository의 TODO [D]도 같이 구현)
    #    쿠키 삭제는 router에서 함
    not_implemented()