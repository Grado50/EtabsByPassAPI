from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import Joint, JointRestraint

router = APIRouter(prefix="/joints", tags=["joints"])


class JointOut(BaseModel):
    name: str
    x: float
    y: float
    z: float


class RestraintOut(BaseModel):
    joint_name: str
    ux: bool
    uy: bool
    uz: bool
    rx: bool
    ry: bool
    rz: bool


@router.get("", response_model=list[JointOut])
def get_joints(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(select(Joint).where(Joint.snapshot_id == sid)).all()


@router.get("/restraints", response_model=list[RestraintOut])
def get_restraints(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(
        select(JointRestraint).where(JointRestraint.snapshot_id == sid)
    ).all()
