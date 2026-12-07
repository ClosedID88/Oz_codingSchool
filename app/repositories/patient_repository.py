from sqlalchemy.ext.asyncio import AsyncSession   # DB 세션 타입

from app.models.patient import Patient            # 환자 DB 모델


# ===== 3.1 환자 등록 [A] =====


# ===== 3.2 환자 목록 조회 [B] =====


# ===== 3.3 환자 상세 조회 [C] =====
async def get_patient_by_id(db: AsyncSession, patient_id: int) -> Patient | None:
    return await db.get(Patient, patient_id)      # 기본키(id)로 환자 조회, 없으면 None


# ===== 3.4 환자 정보 수정 [C] =====
async def save_patient(db: AsyncSession, patient: Patient) -> Patient:
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return patient


# ===== 3.5 환자 삭제 [C] =====