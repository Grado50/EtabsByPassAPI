import json
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import LoadCombo

router = APIRouter(prefix="/load-combos", tags=["load-combos"])


class ComboCase(BaseModel):
    case: str
    factor: float


class LoadComboOut(BaseModel):
    name: str
    type_name: str
    cases: list[ComboCase]


@router.get("", response_model=list[LoadComboOut])
def get_load_combos(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    rows = session.exec(select(LoadCombo).where(LoadCombo.snapshot_id == sid)).all()
    return [
        LoadComboOut(name=r.name, type_name=r.type_name, cases=json.loads(r.cases))
        for r in rows
    ]
