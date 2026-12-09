from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


# ===== 3.1 · 3.2 예측 결과 응답 스키마 [C] =====
class AIAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    record_id: int
    is_pneumonia: bool
    confidence: float
    heatmap_url: str | None
    ai_model: str
    created_at: datetime

    @field_validator("heatmap_url", mode="before")
    @classmethod
    def normalize_heatmap_url(cls, value: str | None) -> str | None:
        if value == "":
            return None
        return value
    