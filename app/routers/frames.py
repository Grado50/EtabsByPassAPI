from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Frame

router = APIRouter(prefix="/frames", tags=["frames"])


class FrameOut(BaseModel):
    name: str
    joint_i: str
    joint_j: str
    section: str
    type_design: int


@router.get("", response_model=list[FrameOut])
def get_frames(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(Frame).where(Frame.snapshot_id == sid)).all()


@router.get("/{name}", response_model=FrameOut)
def get_frame(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    row = session.exec(
        select(Frame).where(Frame.snapshot_id == sid, Frame.name == name)
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Frame '{name}' no encontrado")
    return row
