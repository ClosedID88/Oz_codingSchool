"""테스트용 계정을 만들고 액세스 토큰을 출력하는 개발용 스크립트

실행:
    uv run python -m app.dev.create_test_user           # 일반 직원(staff) 계정
    uv run python -m app.dev.create_test_user --admin   # 관리자(admin) 계정
"""
import argparse
import asyncio

from app.core.db.databases import AsyncSessionLocal, async_engine
from app.core.security import create_access_token, hash_password
from app.models.enums import Department, Gender, Role
from app.models.users import User
from app.repositories import user_repository

TEST_PASSWORD = "Test1234!"                                     # 두 계정 공통 비밀번호 (비밀번호 규칙에 맞춤)

TEST_USERS = {                                                  # 계정 종류별 고정 정보
    "staff": {"email": "staff@test.com", "name": "테스트직원", "phone_number": "01000000001", "role": Role.STAFF},
    "admin": {"email": "admin@test.com", "name": "테스트관리자", "phone_number": "01000000002", "role": Role.ADMIN},
}


async def main(is_admin: bool) -> None:
    info = TEST_USERS["admin" if is_admin else "staff"]

    async with AsyncSessionLocal() as db:                       # API 밖이라 Depends 대신 세션을 직접 엶
        user = await user_repository.get_user_by_email(db, info["email"])
        if user is None:                                        # 처음 실행이면 새로 만듦
            user = User(
                email=info["email"],
                hashed_password=hash_password(TEST_PASSWORD),   # 나중에 B의 로그인 API로도 로그인 가능
                name=info["name"],
                phone_number=info["phone_number"],
                gender=Gender.M,
                department=Department.DEV,
            )
            print("테스트 계정을 새로 만들었습니다.")
        else:
            print("이미 있는 테스트 계정을 사용합니다.")

        user.role = info["role"]                                # 테스트하다 권한이 바뀌었어도 원래대로 되돌림
        user.is_active = True                                   # 비활성으로 바뀌었어도 다시 활성화
        user = await user_repository.save_user(db, user)
        token = create_access_token(user.id)                    # 30분짜리 액세스 토큰

    await async_engine.dispose()                                # DB 연결 정리 (안 하면 종료 시 경고가 뜰 수 있음)

    print(f"이메일: {user.email} / 비밀번호: {TEST_PASSWORD} / 권한: {user.role.value}")
    print(f"액세스 토큰 (30분 유효):\n{token}")


if __name__ == "__main__":                                      # python -m 으로 실행했을 때만 동작
    parser = argparse.ArgumentParser(description="테스트 계정 생성 및 토큰 발급")
    parser.add_argument("--admin", action="store_true", help="관리자 계정으로 만들기")
    args = parser.parse_args()
    asyncio.run(main(args.admin))                               # async 함수 실행