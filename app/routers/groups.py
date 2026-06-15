import json
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import EtabsGroup

router = APIRouter(prefix="/groups", tags=["groups"])


class GroupElement(BaseModel):
    type: str | int
    name: str


class GroupOut(BaseModel):
    name: str
    elements: list[GroupElement]


@router.get("", response_model=list[GroupOut])
def get_groups(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    rows = session.exec(select(EtabsGroup).where(EtabsGroup.snapshot_id == sid)).all()
    return [GroupOut(name=r.name, elements=json.loads(r.elements)) for r in rows]
