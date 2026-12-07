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


# ===== 3.5 환자 삭제 [C] =====