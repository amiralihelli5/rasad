from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class FeedbackCreate(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    type: str = "نامشخص"
    source: str = "ورودی دستی"
    category: str = "بررسی‌نشده"
    order_id: str | None = None

class FeedbackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    type: str
    source: str
    category: str
    order_id: str | None
    created_at: datetime
    reviewed: bool

class AnalysisOut(BaseModel):
    category: str
    sentiment: str
    priority: str
    summary: str
    model_version: str

class EvidenceCreate(BaseModel):
    feedback_id: int
    label: str = Field(pattern="^[SWAI]$")
    relevance: str
    direction: str
    rationale: str
    source: str = "نامشخص"
    data_sufficiency: str = "نیازمند بررسی"
    model_version: str = "manual"
    human_reviewed: bool = False

class EvidenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    feedback_id: int
    label: str
    relevance: str
    direction: str
    rationale: str
    source: str
    data_sufficiency: str
    model_version: str
    human_reviewed: bool
    created_at: datetime
