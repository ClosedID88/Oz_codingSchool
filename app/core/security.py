from datetime import UTC, datetime, timedelta

import bcrypt                                          # 비밀번호 암호화
import jwt                                             # JWT 발급·검증 (pyjwt)
from fastapi import HTTPException, Response

from app.core.config import settings

REFRESH_COOKIE_NAME = "refresh_token"                  # 리프레시 토큰을 담을 쿠키 이름
REFRESH_COOKIE_PATH = "/api/v1/users"                  # 이 경로로 시작하는 요청(재발급, 로그아웃)에만 쿠키가 실려 감


# ===== 비밀번호 =====
def hash_password(password: str) -> str:               # 비밀번호 → 되돌릴 수 없는 해시 문자열
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())   # gensalt(): 매번 다른 소금값을 섞어 같은 비밀번호도 다른 해시가 나옴
    return hashed.decode("utf-8")                      # DB(hashed_password)에 문자열로 저장


def verify_password(password: str, hashed_password: str) -> bool:     # 입력한 비밀번호가 저장된 해시와 같은지
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))


# ===== 토큰 =====
# 페이로드에는 user_id(+ 만료 시각 exp)만 넣는다 (NFR-USER-001)
# Access와 Refresh는 서로 다른 키로 서명해서, 리프레시 토큰을 엑세스 토큰처럼 쓰지 못하게 한다
ACCESS_KEY = settings.SECRET_KEY
REFRESH_KEY = settings.SECRET_KEY + ":refresh"


def _create_token(user_id: int, key: str, expires_delta: timedelta) -> str:
    payload = {
        "user_id": user_id,                            # 최소 식별 정보
        "exp": datetime.now(UTC) + expires_delta,      # 만료 시각 (지나면 decode 시 에러)
    }
    return jwt.encode(payload, key, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: int) -> str:          # 30분짜리 엑세스 토큰
    return _create_token(user_id, ACCESS_KEY, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))


def create_refresh_token(user_id: int) -> str:         # 7일짜리 리프레시 토큰
    return _create_token(user_id, REFRESH_KEY, timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))


def _decode_token(token: str, key: str) -> int:        # 토큰을 검증하고 user_id를 꺼냄
    try:
        payload = jwt.decode(token, key, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:                  # 만료된 토큰
        raise HTTPException(status_code=401, detail="토큰이 만료되었습니다.")
    except jwt.InvalidTokenError:                      # 위조되었거나 형식이 잘못된 토큰
        raise HTTPException(status_code=401, detail="유효하지 않은 토큰입니다.")
    return payload["user_id"]


def decode_access_token(token: str) -> int:            # Authorization 헤더의 엑세스 토큰 검증
    return _decode_token(token, ACCESS_KEY)


def decode_refresh_token(token: str) -> int:           # 쿠키의 리프레시 토큰 검증
    return _decode_token(token, REFRESH_KEY)


# ===== 쿠키 =====
def set_refresh_cookie(response: Response, refresh_token: str) -> None:   # 로그인 시 리프레시 토큰을 쿠키에 담음
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,                                 # 자바스크립트에서 읽을 수 없음 (NFR-USER-001)
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,   # 7일(초 단위)
        samesite="lax",                                # 다른 사이트에서 보낸 요청에는 쿠키를 싣지 않음
        secure=False,                                  # 로컬(http)에서 테스트하므로 False, 실제 배포(https)에서는 True
        path=REFRESH_COOKIE_PATH,
    )


def delete_refresh_cookie(response: Response) -> None: # 로그아웃·탈퇴 시 쿠키 삭제
    response.delete_cookie(key=REFRESH_COOKIE_NAME, path=REFRESH_COOKIE_PATH)