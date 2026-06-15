from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Material

router = APIRouter(prefix="/positions", tags=["positions"])


class CoordCartesian(BaseModel):
    name: str
    X: float
    y: float
    z: float


@router.get("", response_model=list[CoordCartesian])
def get_materials(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(CoordCartesian).where(CoordCartesian.snapshot_id == sid)).all()
