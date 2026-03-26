from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ExerciseCreate, ExerciseLog, ExerciseOut
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["exercises"])


@router.post("/exercises", response_model=ExerciseOut)
def create_exercise(
    payload: ExerciseCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> ExerciseOut:
    row = ExerciseLog(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return ExerciseOut(id=row.id, **payload.model_dump())


@router.get("/exercises", response_model=list[ExerciseOut])
def list_exercises(
    db: Session = Depends(get_db),
    _user: dict = Depends(get_current_user),
) -> list[ExerciseOut]:
    rows = db.execute(select(ExerciseLog).order_by(ExerciseLog.date.desc())).scalars().all()
    return [
        ExerciseOut(
            id=row.id,
            date=row.date,
            scenario=row.scenario,
            participants=row.participants,
            outcomes=row.outcomes,
            lessons_learned=row.lessons_learned,
        )
        for row in rows
    ]
