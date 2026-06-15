from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import LoadCase

router = APIRouter(prefix="/load-cases", tags=["load-cases"])


class LoadCaseOut(BaseModel):
    name: str
    type_name: str
    type_code: int


@router.get("", response_model=list[LoadCaseOut])
def get_load_cases(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(LoadCase).where(LoadCase.snapshot_id == sid)).all()
