from datetime import datetime, timezone

from pydantic import BaseModel, Field
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    type: Mapped[str] = mapped_column(String(64))
    criticality_tier: Mapped[str] = mapped_column(String(32), index=True)
    owner: Mapped[str] = mapped_column(String(128))
    rto_hours: Mapped[float] = mapped_column(Float)
    rpo_hours: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class Dependency(Base):
    __tablename__ = "dependencies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    depends_on_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    dependency_type: Mapped[str] = mapped_column(String(64), default="technical")

    asset = relationship("Asset", foreign_keys=[asset_id])
    depends_on = relationship("Asset", foreign_keys=[depends_on_id])


class ImpactAssessment(Base):
    __tablename__ = "impact_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    scenario: Mapped[str] = mapped_column(String(255))
    financial_impact: Mapped[float] = mapped_column(Float)
    operational_impact: Mapped[float] = mapped_column(Float)
    reputational_impact: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class RecoveryPlan(Base):
    __tablename__ = "recovery_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), index=True)
    steps_json: Mapped[list] = mapped_column(JSON)
    last_reviewed: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    status: Mapped[str] = mapped_column(String(32), default="draft")


class ExerciseLog(Base):
    __tablename__ = "exercise_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[datetime] = mapped_column(DateTime)
    scenario: Mapped[str] = mapped_column(String(255))
    participants: Mapped[str] = mapped_column(Text)
    outcomes: Mapped[str] = mapped_column(Text)
    lessons_learned: Mapped[str] = mapped_column(Text)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AssetCreate(BaseModel):
    name: str
    type: str
    criticality_tier: str
    owner: str
    rto_hours: float
    rpo_hours: float
    status: str = "active"


class AssetOut(AssetCreate):
    id: int


class DependencyCreate(BaseModel):
    asset_id: int
    depends_on_id: int
    dependency_type: str = "technical"


class DependencyOut(DependencyCreate):
    id: int


class BIARequest(BaseModel):
    asset_id: int
    scenario: str
    financial_impact: float
    operational_impact: float
    reputational_impact: float = 0.0


class BIAResponse(BaseModel):
    id: int
    asset_id: int
    scenario: str
    financial_impact: float
    operational_impact: float
    reputational_impact: float
    total_impact_score: float
    disruption_level: str


class PlanCreate(BaseModel):
    asset_id: int
    steps_json: list[dict]
    status: str = "draft"


class PlanOut(BaseModel):
    id: int
    asset_id: int
    steps_json: list[dict]
    last_reviewed: datetime
    status: str


class ExerciseCreate(BaseModel):
    date: datetime
    scenario: str
    participants: str
    outcomes: str
    lessons_learned: str


class ExerciseOut(ExerciseCreate):
    id: int
