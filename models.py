from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

def now_utc():
    return datetime.now(timezone.utc)

class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(30), default="نامشخص")
    source: Mapped[str] = mapped_column(String(120), default="ورودی دستی")
    category: Mapped[str] = mapped_column(String(120), default="بررسی‌نشده")
    order_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False)
    analyses: Mapped[list["Analysis"]] = relationship(back_populates="feedback", cascade="all, delete-orphan")

class Analysis(Base):
    __tablename__ = "analyses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    feedback_id: Mapped[int] = mapped_column(ForeignKey("feedback.id"), index=True)
    category: Mapped[str] = mapped_column(String(120), default="نامشخص")
    sentiment: Mapped[str] = mapped_column(String(40), default="نامشخص")
    priority: Mapped[str] = mapped_column(String(30), default="عادی")
    summary: Mapped[str] = mapped_column(Text, default="")
    model_version: Mapped[str] = mapped_column(String(120), default="rules-v1")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    feedback: Mapped[Feedback] = relationship(back_populates="analyses")

class EvidenceCase(Base):
    __tablename__ = "evidence_cases"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    feedback_id: Mapped[int] = mapped_column(ForeignKey("feedback.id"), index=True)
    label: Mapped[str] = mapped_column(String(1), default="A")
    relevance: Mapped[str] = mapped_column(String(30), default="نامشخص")
    direction: Mapped[str] = mapped_column(String(30), default="نامشخص")
    rationale: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(120), default="نامشخص")
    data_sufficiency: Mapped[str] = mapped_column(String(40), default="نیازمند بررسی")
    model_version: Mapped[str] = mapped_column(String(120), default="manual")
    human_reviewed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
