from pydantic import BaseModel, Field
from datetime import datetime

class FeaturePacket(BaseModel):
    user_id: str
    hour_of_day: int = Field(..., ge=0, le=23)
    day_of_week: int = Field(..., ge=1, le=7)
    social_usage_last_5min: float
    social_ratio: float
    app_switch_rate: float
    notification_spike: float
    unlock_count: int
    avg_session_last_5min: float
    focus_trend: float
    timestamp: datetime

class PredictionResponse(BaseModel):
    prediction: int    # 0 -> Productive, 1 -> Distraction Risk
    probability: float
    intervention: dict | None = None
