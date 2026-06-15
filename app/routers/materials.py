from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Material

router = APIRouter(prefix="/materials", tags=["materials"])


class MaterialOut(BaseModel):
    name: str
    type_name: str
    E: float
    nu: float
    weight: float


@router.get("", response_model=list[MaterialOut])
def get_materials(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(Material).where(Material.snapshot_id == sid)).all()
