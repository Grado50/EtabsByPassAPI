from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.services.db import get_session, resolve_snapshot_id
from app.models.tables import DesignConcreteBeam, DesignConcreteColumn, DesignSteelFrame

router = APIRouter(prefix="/design", tags=["design"])


# ─── Response models ──────────────────────────────────────────────────────────

class ConcreteBeamOut(BaseModel):
    frame_name: str
    station: float
    long_bot: float
    long_top: float
    shear_av_s: float


class ConcreteColumnOut(BaseModel):
    frame_name: str
    station: float
    pmm_combo: str
    pmm_area: float
    v_major_combo: str
    av_major: float
    v_minor_combo: str
    av_minor: float
    error_summary: str
    warning_summary: str


class SteelFrameOut(BaseModel):
    frame_name: str
    station: float
    dcr_total: float
    pmm_combo: str
    v_major_dcr: float
    v_major_combo: str
    v_minor_dcr: float
    v_minor_combo: str
    error_summary: str
    warning_summary: str


# ─── Concreto — vigas ─────────────────────────────────────────────────────────

@router.get("/concrete/beams", response_model=list[ConcreteBeamOut])
def get_concrete_beams(
    project: str | None = None,
    snapshot_id: int | None = None,
    frame_name: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(DesignConcreteBeam).where(DesignConcreteBeam.snapshot_id == sid)
    if frame_name:
        q = q.where(DesignConcreteBeam.frame_name == frame_name)
    return session.exec(q).all()


@router.get("/concrete/beams/{name}", response_model=list[ConcreteBeamOut])
def get_concrete_beam(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(
        select(DesignConcreteBeam).where(
            DesignConcreteBeam.snapshot_id == sid,
            DesignConcreteBeam.frame_name == name,
        )
    ).all()


# ─── Concreto — columnas ──────────────────────────────────────────────────────

@router.get("/concrete/columns", response_model=list[ConcreteColumnOut])
def get_concrete_columns(
    project: str | None = None,
    snapshot_id: int | None = None,
    frame_name: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(DesignConcreteColumn).where(DesignConcreteColumn.snapshot_id == sid)
    if frame_name:
        q = q.where(DesignConcreteColumn.frame_name == frame_name)
    return session.exec(q).all()


@router.get("/concrete/columns/{name}", response_model=list[ConcreteColumnOut])
def get_concrete_column(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(
        select(DesignConcreteColumn).where(
            DesignConcreteColumn.snapshot_id == sid,
            DesignConcreteColumn.frame_name == name,
        )
    ).all()


# ─── Acero ────────────────────────────────────────────────────────────────────

@router.get("/steel", response_model=list[SteelFrameOut])
def get_steel_frames(
    project: str | None = None,
    snapshot_id: int | None = None,
    frame_name: str | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    q = select(DesignSteelFrame).where(DesignSteelFrame.snapshot_id == sid)
    if frame_name:
        q = q.where(DesignSteelFrame.frame_name == frame_name)
    return session.exec(q).all()


@router.get("/steel/{name}", response_model=list[SteelFrameOut])
def get_steel_frame(
    name: str,
    project: str | None = None,
    snapshot_id: int | None = None,
    session: Session = Depends(get_session),
):
    sid = resolve_snapshot_id(session, project, snapshot_id)
    return session.exec(
        select(DesignSteelFrame).where(
            DesignSteelFrame.snapshot_id == sid,
            DesignSteelFrame.frame_name == name,
        )
    ).all()
