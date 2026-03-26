from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Asset, BIARequest, BIAResponse, ImpactAssessment
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["bia"])


def _impact_level(score: float) -> str:
    if score >= 75:
        return "critical"
    if score >= 45:
        return "high"
    if score >= 20:
        return "moderate"
    return "low"


@router.post("/bia", response_model=BIAResponse)
def create_bia(
    payload: BIARequest,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> BIAResponse:
    if not db.get(Asset, payload.asset_id):
        raise HTTPException(status_code=404, detail="Asset not found")

    row = ImpactAssessment(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)

    total = row.financial_impact + row.operational_impact + row.reputational_impact
    return BIAResponse(
        id=row.id,
        asset_id=row.asset_id,
        scenario=row.scenario,
        financial_impact=row.financial_impact,
        operational_impact=row.operational_impact,
        reputational_impact=row.reputational_impact,
        total_impact_score=round(total, 2),
        disruption_level=_impact_level(total),
    )


@router.get("/bia", response_model=list[BIAResponse])
def list_bia(
    asset_id: int | None = None,
    db: Session = Depends(get_db),
    _user: dict = Depends(get_current_user),
) -> list[BIAResponse]:
    query = select(ImpactAssessment).order_by(ImpactAssessment.id.desc())
    if asset_id is not None:
        query = query.where(ImpactAssessment.asset_id == asset_id)
    rows = db.execute(query).scalars().all()

    result: list[BIAResponse] = []
    for row in rows:
        total = row.financial_impact + row.operational_impact + row.reputational_impact
        result.append(
            BIAResponse(
                id=row.id,
                asset_id=row.asset_id,
                scenario=row.scenario,
                financial_impact=row.financial_impact,
                operational_impact=row.operational_impact,
                reputational_impact=row.reputational_impact,
                total_impact_score=round(total, 2),
                disruption_level=_impact_level(total),
            )
        )
    return result
