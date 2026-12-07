from app.core.config import BASE_DIR

from app.schemas.patients import PatientUpdateRequest

from fastapi import HTTPException                 # 에러 응답을 보내는 도구
from sqlalchemy.ext.asyncio import AsyncSession   # DB 세션 타입

from app.models.patient import Patient            # 환자 DB 모델
from app.repositories import patient_repository   # 환자 DB 함수 모음


# ===== 3.1 환자 등록 [A] =====


# ===== 3.2 환자 목록 조회 [B] =====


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
        file_path.unlink(missing_ok=True)                                     # 파일 삭제