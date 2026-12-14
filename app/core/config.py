from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_USER: str = "root"
    DB_PASSWORD: str = "password1234"
    DB_HOST: str = "localhost"
    DB_PORT: str = "3306"
    DB_NAME: str = "ai_health"

    # Redis 연결 설정
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # JWT (NFR-USER-001)
    SECRET_KEY: str                              # 토큰 서명용 비밀 키 (기본값 없음 → .env에 없으면 서버 시작 시 에러)
    JWT_ALGORITHM: str = "HS256"                 # 토큰 서명 방식
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30        # Access Token 만료: 30분
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7           # Refresh Token 만료: 7일

    model_config = {
        "env_file": ".env",                      # .env 파일에서 값을 읽어 옴
        "extra": "ignore"                        # .env에 여기 없는 항목이 있어도 무시
    }


settings = Settings()

# 파일 저장 경로 (설계 문서 1.6)
BASE_DIR = Path(__file__).resolve().parent.parent.parent   # 프로젝트 맨 위 폴더 (app/core/config.py에서 3단계 위)
XRAY_DIR = BASE_DIR / "media" / "xrays"                     # X-Ray 이미지 저장 폴더