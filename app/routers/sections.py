import json
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import SectionFrame, SectionArea

router = APIRouter(prefix="/sections", tags=["sections"])


class SectionFrameOut(BaseModel):
    name: str
    material: str
    shape: str
    dims: dict


class SectionAreaOut(BaseModel):
    name: str
    material: str
    type_name: str
    thickness: float


@router.get("/frames", response_model=list[SectionFrameOut])
def get_sections_frames(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    rows = session.exec(select(SectionFrame).where(SectionFrame.snapshot_id == sid)).all()
    return [
        SectionFrameOut(name=r.name, material=r.material, shape=r.shape, dims=json.loads(r.dims))
        for r in rows
    ]


@router.get("/areas", response_model=list[SectionAreaOut])
def get_sections_areas(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(SectionArea).where(SectionArea.snapshot_id == sid)).all()
