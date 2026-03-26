from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Asset, AssetCreate, AssetOut, Dependency, DependencyCreate, DependencyOut
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["assets"])


@router.post("/assets", response_model=AssetOut)
def create_asset(
    payload: AssetCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> AssetOut:
    existing = db.execute(select(Asset).where(Asset.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Asset name already exists")

    asset = Asset(**payload.model_dump())
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return AssetOut(id=asset.id, **payload.model_dump())


@router.get("/assets", response_model=list[AssetOut])
def list_assets(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[AssetOut]:
    rows = db.execute(select(Asset).order_by(Asset.id.asc())).scalars().all()
    return [
        AssetOut(
            id=row.id,
            name=row.name,
            type=row.type,
            criticality_tier=row.criticality_tier,
            owner=row.owner,
            rto_hours=row.rto_hours,
            rpo_hours=row.rpo_hours,
            status=row.status,
        )
        for row in rows
    ]


@router.post("/dependencies", response_model=DependencyOut)
def create_dependency(
    payload: DependencyCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> DependencyOut:
    if payload.asset_id == payload.depends_on_id:
        raise HTTPException(status_code=400, detail="Asset cannot depend on itself")

    asset = db.get(Asset, payload.asset_id)
    depends_on = db.get(Asset, payload.depends_on_id)
    if not asset or not depends_on:
        raise HTTPException(status_code=404, detail="Asset reference not found")

    relation = Dependency(**payload.model_dump())
    db.add(relation)
    db.commit()
    db.refresh(relation)
    return DependencyOut(id=relation.id, **payload.model_dump())


@router.get("/dependencies", response_model=list[DependencyOut])
def list_dependencies(
    db: Session = Depends(get_db),
    _user: dict = Depends(get_current_user),
) -> list[DependencyOut]:
    rows = db.execute(select(Dependency).order_by(Dependency.id.asc())).scalars().all()
    return [
        DependencyOut(
            id=row.id,
            asset_id=row.asset_id,
            depends_on_id=row.depends_on_id,
            dependency_type=row.dependency_type,
        )
        for row in rows
    ]
