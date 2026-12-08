from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_analysis_results import AIAnalysisResult


# ===== 3.1 폐렴 예측 실행 [B] =====

async def get_result_by_record_and_model(
    db: AsyncSession,
    record_id: int,
    ai_model: str,
) -> AIAnalysisResult | None:
    stmt = (
        select(AIAnalysisResult)
        .where(
            AIAnalysisResult.record_id == record_id,
            AIAnalysisResult.ai_model == ai_model,
        )
        .order_by(
            AIAnalysisResult.created_at.desc(),
            AIAnalysisResult.id.desc(),
        )
        .limit(1)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def save_result(
    db: AsyncSession,
    result: AIAnalysisResult,
) -> AIAnalysisResult:
    db.add(result)
    await db.flush()
    await db.refresh(result)
    await db.commit()
    return result


# ===== 3.2 예측 결과 목록 조회 [C] =====
async def get_results_by_record_id(
    db: AsyncSession,
    record_id: int,
) -> list[AIAnalysisResult]:
    stmt = (
        select(AIAnalysisResult)
        .where(AIAnalysisResult.record_id == record_id)
        .order_by(
            AIAnalysisResult.created_at.desc(),
            AIAnalysisResult.id.desc(),
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
