from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

# --- Схемы для Telemetry ---
class TelemetryResponse(BaseModel):
    status: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    azimuth: Optional[float] = None

# --- Схемы для Polls ---
class QuestionBase(BaseModel):
    question_text: str = Field(..., max_length=150)

class QuestionCreate(QuestionBase):
    pass

class QuestionResponse(QuestionBase):
    id: str = Field(alias="_id") # FastAPI автоматически смапит _id из MongoDB в поле id
    pub_date: datetime

    model_config = ConfigDict(populate_by_name=True)