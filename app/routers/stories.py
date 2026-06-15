from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Story

router = APIRouter(prefix="/stories", tags=["stories"])


class StoryOut(BaseModel):
    name: str
    elevation: float
    height: float
    is_master: bool


@router.get("", response_model=list[StoryOut])
def get_stories(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    rows = session.exec(
        select(Story).where(Story.snapshot_id == sid).order_by(Story.elevation.desc())
    ).all()
    return rows
