from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import LoadPattern

router = APIRouter(prefix="/load-patterns", tags=["load-patterns"])


class LoadPatternOut(BaseModel):
    name: str
    type_name: str
    self_weight_factor: float


@router.get("", response_model=list[LoadPatternOut])
def get_load_patterns(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(LoadPattern).where(LoadPattern.snapshot_id == sid)).all()
