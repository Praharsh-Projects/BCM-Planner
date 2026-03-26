import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import (
    Asset,
    ExerciseLog,
    ImpactAssessment,
    LoginRequest,
    RecoveryPlan,
    TokenResponse,
)
from .routes.assets import router as assets_router
from .routes.bia import router as bia_router
from .routes.exercises import router as exercises_router
from .routes.plans import router as plans_router
from .security import authenticate_user, create_access_token, get_current_user

app = FastAPI(title="BCM Planner", version="1.0.0")

origins = [
    origin.strip()
    for origin in os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:5175").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    user = authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return TokenResponse(access_token=token)


@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> dict:
    assets_total = db.execute(select(func.count(Asset.id))).scalar_one()
    plans_total = db.execute(select(func.count(RecoveryPlan.id))).scalar_one()
    exercises_total = db.execute(select(func.count(ExerciseLog.id))).scalar_one()
    impact_total = db.execute(select(func.count(ImpactAssessment.id))).scalar_one()

    tier_rows = db.execute(
        select(Asset.criticality_tier, func.count(Asset.id)).group_by(Asset.criticality_tier)
    ).all()
    tier_breakdown = {tier: count for tier, count in tier_rows}

    rto_breaches = db.execute(select(func.count(Asset.id)).where(Asset.rto_hours > 24)).scalar_one()
    rpo_breaches = db.execute(select(func.count(Asset.id)).where(Asset.rpo_hours > 4)).scalar_one()

    plan_coverage = round((plans_total / assets_total) * 100, 2) if assets_total else 0.0

    return {
        "assets_total": assets_total,
        "plans_total": plans_total,
        "impact_assessments_total": impact_total,
        "exercise_logs_total": exercises_total,
        "plan_coverage_percent": plan_coverage,
        "tier_breakdown": tier_breakdown,
        "rto_breaches": rto_breaches,
        "rpo_breaches": rpo_breaches,
    }


app.include_router(assets_router)
app.include_router(bia_router)
app.include_router(plans_router)
app.include_router(exercises_router)
