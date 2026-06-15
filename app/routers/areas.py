import json
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Area

router = APIRouter(prefix="/areas", tags=["areas"])


class AreaOut(BaseModel):
    name: str
    joints: list[str]
    section: str


@router.get("", response_model=list[AreaOut])
def get_areas(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    rows = session.exec(select(Area).where(Area.snapshot_id == sid)).all()
    return [AreaOut(name=r.name, joints=json.loads(r.joints), section=r.section) for r in rows]


@router.get("/{name}", response_model=AreaOut)
def get_area(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    row = session.exec(
        select(Area).where(Area.snapshot_id == sid, Area.name == name)
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Area '{name}' no encontrada")
    return AreaOut(name=row.name, joints=json.loads(row.joints), section=row.section)
