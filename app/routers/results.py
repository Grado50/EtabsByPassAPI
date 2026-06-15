from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import (
    ResultFrameForce, ResultJointReact, ResultModalPeriod,
    ResultBaseReact, ResultStoryDrift,
)

router = APIRouter(prefix="/results", tags=["results"])


# ─── Response models ──────────────────────────────────────────────────────────

class FrameForceOut(BaseModel):
    frame_name: str
    load_case: str
    step_type: str
    step_num: float
    station: float
    P: float
    V2: float
    V3: float
    T: float
    M2: float
    M3: float


class JointReactOut(BaseModel):
    joint_name: str
    load_case: str
    step_type: str
    step_num: float
    F1: float
    F2: float
    F3: float
    M1: float
    M2: float
    M3: float


class ModalPeriodOut(BaseModel):
    load_case: str
    mode_num: int
    period: float
    frequency: float
    circ_freq: float


class BaseReactOut(BaseModel):
    load_case: str
    step_type: str
    step_num: float
    FX: float
    FY: float
    FZ: float
    MX: float
    MY: float
    MZ: float


class StoryDriftOut(BaseModel):
    story: str
    load_case: str
    step_type: str
    step_num: float
    direction: str
    drift: float


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/frames", response_model=list[FrameForceOut])
def get_frame_forces(
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    frame_name: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultFrameForce).where(ResultFrameForce.snapshot_id == sid)
    if load_case:
        q = q.where(ResultFrameForce.load_case == load_case)
    if frame_name:
        q = q.where(ResultFrameForce.frame_name == frame_name)
    return session.exec(q).all()


@router.get("/frames/{name}", response_model=list[FrameForceOut])
def get_frame_forces_by_name(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultFrameForce).where(
        ResultFrameForce.snapshot_id == sid,
        ResultFrameForce.frame_name == name,
    )
    if load_case:
        q = q.where(ResultFrameForce.load_case == load_case)
    return session.exec(q).all()


@router.get("/reactions", response_model=list[JointReactOut])
def get_reactions(
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultJointReact).where(ResultJointReact.snapshot_id == sid)
    if load_case:
        q = q.where(ResultJointReact.load_case == load_case)
    return session.exec(q).all()


@router.get("/reactions/{joint}", response_model=list[JointReactOut])
def get_reactions_by_joint(
    joint: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultJointReact).where(
        ResultJointReact.snapshot_id == sid,
        ResultJointReact.joint_name == joint,
    )
    if load_case:
        q = q.where(ResultJointReact.load_case == load_case)
    return session.exec(q).all()


@router.get("/modal", response_model=list[ModalPeriodOut])
def get_modal(
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(
        select(ResultModalPeriod)
        .where(ResultModalPeriod.snapshot_id == sid)
        .order_by(ResultModalPeriod.mode_num)
    ).all()


@router.get("/base-reactions", response_model=list[BaseReactOut])
def get_base_reactions(
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultBaseReact).where(ResultBaseReact.snapshot_id == sid)
    if load_case:
        q = q.where(ResultBaseReact.load_case == load_case)
    return session.exec(q).all()


@router.get("/story-drifts", response_model=list[StoryDriftOut])
def get_story_drifts(
    project: str | None = None,
    snapshot_id: int | None = None,
    load_case: str | None = None,
    story: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(ResultStoryDrift).where(ResultStoryDrift.snapshot_id == sid)
    if load_case:
        q = q.where(ResultStoryDrift.load_case == load_case)
    if story:
        q = q.where(ResultStoryDrift.story == story)
    return session.exec(q).all()
