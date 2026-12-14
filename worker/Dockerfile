# 1) 베이스 이미지: 파이썬 3.13이 깔린 가벼운 리눅스
FROM python:3.13-slim

# 2) uv 설치
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3) 환경 변수
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# 4) 컨테이너 안의 작업 폴더
WORKDIR /app

# 5) 패키지 목록 파일만 먼저 복사
COPY pyproject.toml uv.lock ./

# 6) AI Worker 의존성 설치
#    --no-default-groups : 기본 의존성 그룹 제외
#    --group ai : AI Worker 의존성 그룹 설치
RUN uv sync --frozen --no-default-groups --group ai --no-install-project

# 7) Worker 코드 및 모델 가중치 복사
COPY worker/ ./worker/

# 8) Worker 실행
# 컨테이너 종료 시 SIGINT를 전달하여 Worker 종료 및 자원 정리 수행
STOPSIGNAL SIGINT

CMD ["python", "-m", "worker.main"]