# 1) 베이스 이미지: 파이썬 3.13이 깔린 가벼운 리눅스
FROM python:3.13-slim

# 2) uv 설치: uv 공식 이미지에서 실행 파일만 복사 (팀이 pip 대신 uv를 쓰므로)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3) 환경 변수
#    PYTHONDONTWRITEBYTECODE=1 : .pyc 캐시 파일을 만들지 않음
#    PYTHONUNBUFFERED=1        : 로그가 바로 터미널에 보이게 함
#    UV_PROJECT_ENVIRONMENT    : 가상환경을 /app 밖(/opt/venv)에 만듦 (2번 과제에서 /app에 로컬 폴더를 연결해도 안 사라지게)
#    PATH                      : 가상환경 안의 uvicorn, alembic을 바로 실행할 수 있게 함
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# 4) 컨테이너 안의 작업 폴더
WORKDIR /app

# 5) 패키지 목록 파일만 먼저 복사 (코드만 바뀌면 다음 단계를 캐시로 건너뜀)
COPY pyproject.toml uv.lock ./

# 6) 패키지 설치 (강의의 pip install -r requirements.txt 자리)
#    --frozen : uv.lock에 적힌 버전 그대로 설치
#    --no-dev : 개발용 패키지 제외
#    --no-install-project : 우리 프로젝트 자체는 설치하지 않고 패키지만 설치
RUN uv sync --frozen --no-dev --no-install-project

# 7) 나머지 코드 전체 복사 (.dockerignore에 적은 파일은 빠짐)
COPY . .

# 8) 이 컨테이너가 8000번 포트를 쓴다고 표시
EXPOSE 8000

# 9) 컨테이너가 시작될 때 실행할 명령 (--reload는 2번 과제의 compose에서 추가)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]