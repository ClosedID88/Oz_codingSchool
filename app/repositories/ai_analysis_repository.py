from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_analysis_results import AIAnalysisResult


# ===== 3.1 폐렴 예측 실행 [B] =====
# TODO(B): 같은 진료기록 + 같은 모델로 저장된 결과 찾기
#   async def get_result_by_record_and_model(db: AsyncSession, record_id: int, ai_model: str) -> AIAnalysisResult | None:
# TODO(B): 예측 결과 저장하기
#   async def save_result(db: AsyncSession, result: AIAnalysisResult) -> AIAnalysisResult:


# ===== 3.2 예측 결과 목록 조회 [C] =====
async def get_results_by_record_id(
    db: AsyncSession, record_id: int
) -> list[AIAnalysisResult]:
    result = await db.execute(
        select(AIAnalysisResult)
        .where(AIAnalysisResult.record_id == record_id)
        .order_by(
            AIAnalysisResult.created_at.desc(),
            AIAnalysisResult.id.desc(),
        )
    )

    return list(result.scalars().all())
