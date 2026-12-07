from fastapi import APIRouter

router = APIRouter(prefix="/patients", tags=["patients"])   # main.py에서 /api/v1이 앞에 붙음 → /api/v1/patients
                                                             # tags: Swagger에서 API를 묶어 보여 줄 그룹 이름


# ===== 3.1 환자 등록 [A] =====


# ===== 3.2 환자 목록 조회 [B] =====


# ===== 3.3 환자 상세 조회 [C] =====


# ===== 3.4 환자 정보 수정 [C] =====


# ===== 3.5 환자 삭제 [C] =====