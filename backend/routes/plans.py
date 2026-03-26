from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Asset, PlanCreate, PlanOut, RecoveryPlan
from ..security import get_current_user, require_roles
from ..services.report_generator import generate_plan_pdf

router = APIRouter(prefix="", tags=["plans"])


@router.post("/plans", response_model=PlanOut)
def upsert_plan(
    payload: PlanCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> PlanOut:
    asset = db.get(Asset, payload.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    existing = db.execute(select(RecoveryPlan).where(RecoveryPlan.asset_id == payload.asset_id)).scalar_one_or_none()
    if existing:
        existing.steps_json = payload.steps_json
        existing.status = payload.status
        db.commit()
        db.refresh(existing)
        return PlanOut(
            id=existing.id,
            asset_id=existing.asset_id,
            steps_json=existing.steps_json,
            last_reviewed=existing.last_reviewed,
            status=existing.status,
        )

    row = RecoveryPlan(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return PlanOut(
        id=row.id,
        asset_id=row.asset_id,
        steps_json=row.steps_json,
        last_reviewed=row.last_reviewed,
        status=row.status,
    )


@router.get("/plans", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[PlanOut]:
    rows = db.execute(select(RecoveryPlan).order_by(RecoveryPlan.id.desc())).scalars().all()
    return [
        PlanOut(
            id=row.id,
            asset_id=row.asset_id,
            steps_json=row.steps_json,
            last_reviewed=row.last_reviewed,
            status=row.status,
        )
        for row in rows
    ]


@router.get("/plans/{asset_id}", response_model=PlanOut)
def get_plan(asset_id: int, db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> PlanOut:
    row = db.execute(select(RecoveryPlan).where(RecoveryPlan.asset_id == asset_id)).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Plan not found")

    return PlanOut(
        id=row.id,
        asset_id=row.asset_id,
        steps_json=row.steps_json,
        last_reviewed=row.last_reviewed,
        status=row.status,
    )


@router.get("/plans/{asset_id}/pdf")
def export_plan_pdf(
    asset_id: int,
    db: Session = Depends(get_db),
    _user: dict = Depends(get_current_user),
) -> Response:
    plan = db.execute(select(RecoveryPlan).where(RecoveryPlan.asset_id == asset_id)).scalar_one_or_none()
    asset = db.get(Asset, asset_id)
    if not plan or not asset:
        raise HTTPException(status_code=404, detail="Plan not found")

    pdf_bytes = generate_plan_pdf(
        asset_name=asset.name,
        owner=asset.owner,
        rto_hours=asset.rto_hours,
        rpo_hours=asset.rpo_hours,
        steps=plan.steps_json,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={asset.name.lower().replace(' ', '_')}_recovery_plan.pdf"},
    )
