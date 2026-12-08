import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from starlette.staticfiles import StaticFiles
from starlette.responses import FileResponse

from app.apis.admin import router as admin_router            # 회원 관리 API (관리자)
from app.apis.practice_apis import router as practice_router
from app.apis.users import router as users_router            # 회원 API
from app.apis.medical_records import router as medical_records_router   # 진료기록 API
from app.apis.patients import router as patients_router                 # 환자 API
from app.apis.ai_analyses import router as ai_analyses_router           # AI 폐렴 예측 API (7일차)

from app.core.config import XRAY_DIR
from worker.model import load_model                                     # AI 폐렴 예측 모델 불러오기 (7일차)

API_PREFIX = "/api/v1"                                       # 설계 문서 1.1: 모든 API 주소 앞에 붙는 공통 경로

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model()                                             # 서버 시작 시 모델을 한 번만 메모리에 올림 (설계 문서 1.6)
    yield                                                    # ← 여기서 서버가 요청을 받기 시작함


app = FastAPI(lifespan=lifespan)
app.include_router(practice_router)
app.include_router(users_router, prefix=API_PREFIX)          # /users/... → /api/v1/users/...
app.include_router(admin_router, prefix=API_PREFIX)          # /admin/... → /api/v1/admin/...
app.include_router(patients_router, prefix=API_PREFIX)          # /patients/... → /api/v1/patients/...
app.include_router(medical_records_router, prefix=API_PREFIX)   # /medical-records/... → /api/v1/medical-records/...
app.include_router(ai_analyses_router, prefix=API_PREFIX)       # /medical-records/{id}/predict, /analyses (7일차)


BASE_DIR = Path(__file__).resolve().parent.parent

# 만약 static, media 폴더가 존재하지 않으면 생성
if not (BASE_DIR / "static").exists():
    os.mkdir(BASE_DIR / "static")


# media/xrays 폴더가 없으면 만듦 (있으면 그냥 넘어감)
if not (BASE_DIR / "media").exists():
    os.mkdir(BASE_DIR / "media")
XRAY_DIR.mkdir(parents=True, exist_ok=True)                  


# 'static' 폴더를 '/static' 경로로 마운트 (CSS, JS 파일 서빙용)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
# 'media' 폴더를 '/media' 경로로 마운트 (사용자 업로드 파일 서빙용)
app.mount("/media", StaticFiles(directory=BASE_DIR / "media"), name="media")


@app.get(path="/healthcheck", status_code=200, include_in_schema=False)
async def healthcheck():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/{path:path}", include_in_schema=False)
async def catch_all(path: str):
    # API나 정적 파일 경로는 제외 (FastAPI가 먼저 매칭하지 못한 경우에만 실행됨)
    if (
        path.startswith("api/v1")
        or path.startswith("static/")
        or path.startswith("media/")
    ):
        from fastapi import HTTPException

        raise HTTPException(status_code=404)
    return FileResponse(BASE_DIR / "static" / "index.html")
