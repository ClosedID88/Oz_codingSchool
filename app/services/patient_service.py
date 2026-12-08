import logging

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import BASE_DIR
from app.models.enums import Gender
from app.models.patient import Patient
from app.repositories import patient_repository
from app.schemas.patients import PatientUpdateRequest

logger = logging.getLogger(__name__)              # 이 파일용 로그 기록 도구 (로그에 파일 위치가 함께 찍힘)


# ===== 3.1 환자 등록 [A] =====
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.schemas.patients import PatientCreate
from app.repositories import patient_repository


async def create_patient(db: AsyncSession, data: PatientCreate) -> Patient:
    return await patient_repository.create_patient(db, data)

# ===== 3.2 환자 목록 조회 [B] =====

async def get_patients(
    db: AsyncSession,
    name: str | None,
    gender: Gender | None,
    min_age: int | None,
    max_age: int | None,
) -> list[Patient]:
    return await patient_repository.get_patients(db, name, gender, min_age, max_age)


# ===== 3.3 환자 상세 조회 [C] =====
async def get_patient(db: AsyncSession, patient_id: int) -> Patient:
    patient = await patient_repository.get_patient_by_id(db, patient_id)   # DB에서 환자 꺼내기
    if patient is None:                                                    # 환자가 없으면
        raise HTTPException(status_code=404, detail="존재하지 않는 환자입니다.")   # 설계 3.3 실패 응답 404
    return patient                                                         # 찾았으면 환자 객체를 그대로 돌려줌


# ===== 3.4 환자 정보 수정 [C] =====
async def update_patient(db: AsyncSession, patient_id: int, data: PatientUpdateRequest) -> Patient:
    patient = await get_patient(db, patient_id)
    if data.name is not None:                                    # 이름을 보냈을 때 이름 수정
        patient.name = data.name                                 
    if data.phone_number is not None:                            # 연락처를 보냈을 때 연락처 수정
        patient.phone = data.phone_number                        # DB 컬럼 이름은 phone (1.3)
    return await patient_repository.save_patient(db, patient)    # 저장 후 수정된 환자 돌려줌


# ===== 3.5 환자 삭제 [C] =====
async def delete_patient(db: AsyncSession, patient_id: int) -> None:
    await get_patient(db, patient_id)
    image_urls = await patient_repository.get_xray_urls_by_patient_id(db, patient_id)
    await patient_repository.delete_patient(db, patient_id)                   # DB 삭제 (진료기록 · X-Ray CASCADE)
    for image_url in image_urls:
        file_path = BASE_DIR / image_url.lstrip("/")                          # /media/xrays/a.png → 프로젝트/media/xrays/a.png
        try:
            file_path.unlink(missing_ok=True)                                 # 파일 삭제 (없으면 그냥 넘어감)
        except OSError:                                                       # 권한 문제 등으로 지우지 못하면
            logger.warning("X-Ray 파일 삭제 실패: %s", file_path)                # 남은 파일 경로를 서버 로그에 기록하고 다음 파일 계속
