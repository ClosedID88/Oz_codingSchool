from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.enums import Department
from app.models.users import User


# ===== 공통 함수 (여러 API에서 같이 사용) =====
async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    return await db.get(User, user_id)                          # 기본키(id)로 조회, 없으면 None


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))   # SELECT * FROM users WHERE email = ...
    return result.scalar_one_or_none()                          # 1명이면 User, 없으면 None (email은 unique)


async def get_user_by_phone_number(db: AsyncSession, phone_number: str) -> User | None:
    result = await db.execute(select(User).where(User.phone_number == phone_number))
    return result.scalar_one_or_none()                          # phone_number도 unique


async def save_user(db: AsyncSession, user: User) -> User:
    db.add(user)                                                # 새 회원이면 추가, 이미 있는 회원이면 변경 내용 반영 대상
    await db.commit()                                           # DB에 실제로 저장 (async_get_db는 자동 저장을 안 함)
    await db.refresh(user)                                      # DB가 채운 값(id, created_at 등)을 다시 읽어 옴
    return user


# ===== 각자 구현 =====
# [C] 회원 목록 조회 (REQ-USER-004)
async def get_users(db: AsyncSession, query: str | None, department: Department | None) -> list[User]:
    stmt = select(User)                                         # 1. 기본: 전체 회원
    if query:                                                   # 2. 이름 또는 이메일에 검색어가 들어간 회원만
        stmt = stmt.where(or_(User.name.contains(query), User.email.contains(query)))
    if department:                                              # 3. 고른 부서 회원만
        stmt = stmt.where(User.department == department)
    stmt = stmt.order_by(User.id)                               # 4. ID 순서대로 정렬
    result = await db.execute(stmt)
    return list(result.scalars().all())                         # 5. 목록으로 반환


# [D] 회원 삭제 (REQ-USER-009)
async def delete_user(db: AsyncSession, user: User) -> None:
    await db.delete(user)
    await db.commit()