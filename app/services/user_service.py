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


# ===== [A] 회원가입 (REQ-USER-001, 설계 3.1) =====
async def signup(db: AsyncSession, data: SignupRequest) -> User:
    # 1. 이메일 중복 확인
    if await user_repository.get_user_by_email(db, data.email) is not None:      # 같은 이메일 회원이 있으면
        raise HTTPException(status_code=400, detail="이미 가입된 이메일입니다.")

    # 2. 휴대폰 번호 중복 확인
    if await user_repository.get_user_by_phone_number(db, data.phone_number) is not None:
        raise HTTPException(status_code=400, detail="이미 가입된 휴대폰 번호입니다.")

    # 3. User 생성
    user = User(
        email=data.email,
        hashed_password=security.hash_password(data.password),   # 비밀번호는 암호화해서 저장 (원문 저장 금지)
        name=data.name,
        department=data.department,                               # 스키마에서 이미 enum으로 바뀌어 있음
        gender=data.gender,
        phone_number=data.phone_number,
        role=Role.PENDING,                                        # 가입 직후는 승인 대기, 관리자가 나중에 바꿈
    )

    # 4. 저장 후 반환 (router가 UserResponse 항목만 골라서 응답 → 비밀번호는 응답에 안 나감)
    return await user_repository.save_user(db, user)


# ===== [B] 로그인 (REQ-USER-002, 설계 3.2) =====
from fastapi import HTTPException, status

async def login(db: AsyncSession, email: str, password: str) -> tuple[str, str]:

    # 1. 이메일로 회원 조회, 없거나 비밀번호 불일치(security.verify_password) → 401
    user: User | None = await user_repository.get_user_by_email(db, email=email)
    if not user or not security.verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다.",
        )
    
    # 2. is_active가 False → 403
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="비활성화된 계정입니다.",
        )
    
    # 3. (액세스 토큰, 리프레시 토큰) 반환 (security.create_access_token, create_refresh_token)
    #    쿠키 저장은 router에서 함

    access_token = security.create_access_token(user.id)
    refresh_token = security.create_refresh_token(user.id)
    return access_token, refresh_token



# ===== [B] 토큰 재발급 (NFR-USER-001, 설계 3.3) =====
async def refresh_access_token(db: AsyncSession, refresh_token: str | None) -> str:

    # 1. 쿠키가 없으면(None) → 401
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="리프레시 토큰이 없습니다. 다시 로그인해 주세요.",
        )
    
    # 2. security.decode_refresh_token으로 user_id 꺼내기 (만료·위조면 자동 401)
    user_id: int = security.decode_refresh_token(refresh_token)

    # 3. 회원이 없거나 비활성이면 → 401
    user: User | None = await user_repository.get_user_by_id(db, user_id=user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않거나 비활성화된 계정입니다.",
        )
    
    # 4. 새 액세스 토큰 반환
    return security.create_access_token(user.id)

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



# ===== [D] 회원 정보 수정 (REQ-USER-007, 설계 3.8) =====
async def update_me(db: AsyncSession, user: User, data: MeUpdateRequest) -> User:
    # 휴대폰 번호 중복 확인
    if data.phone_number is not None:
        existing_user = await user_repository.get_user_by_phone_number(
            db, data.phone_number
        )
        if existing_user is not None and existing_user.id != user.id:
            raise HTTPException(
                status_code=400,
                detail="이미 가입된 휴대폰 번호입니다."
            )
        user.phone_number = data.phone_number

    # 부서 수정
    if data.department is not None:
        user.department = data.department

    # 변경된 회원 정보 저장 및 반환
    return await user_repository.save_user(db, user)


# ===== [A] 비밀번호 변경 (REQ-USER-008, 설계 3.9) =====
async def change_password(db: AsyncSession, user: User, data: PasswordChangeRequest) -> None:
    # 1. 기존 비밀번호 확인
    if user.hashed_password is None or not security.verify_password(
        data.current_password, user.hashed_password                   # 입력한 기존 비밀번호 vs DB에 저장된 해시
    ):
        raise HTTPException(status_code=400, detail="기존 비밀번호가 일치하지 않습니다.")

    # 2. 새 비밀번호를 암호화해서 저장
    user.hashed_password = security.hash_password(data.new_password)  # 새 비밀번호 규칙은 schema가 이미 검사함
    await user_repository.save_user(db, user)                         # commit까지 해야 DB에 반영됨


# ===== [D] 회원 탈퇴 (REQ-USER-009, 설계 3.10) =====
async def withdraw(db: AsyncSession, user: User) -> None:
    await user_repository.delete_user(db, user)
    #    쿠키 삭제는 router에서 함
