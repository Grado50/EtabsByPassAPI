from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.services.db import get_session
from app.models.tables import Snapshot
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/projects", tags=["projects"])


class SnapshotInfo(BaseModel):
    id: int
    project_name: str
    synced_at: datetime
    units: str
    model_path: str


@router.get("", response_model=list[SnapshotInfo], summary="Lista todos los proyectos sincronizados")
def get_projects(session: Session = Depends(get_session)):
    rows = session.exec(select(Snapshot).order_by(Snapshot.synced_at.desc())).all()
    return rows


@router.get("/{project_name}/snapshots", response_model=list[SnapshotInfo], summary="Historial de syncs de un proyecto")
def get_project_snapshots(project_name: str, session: Session = Depends(get_session)):
    rows = session.exec(
        select(Snapshot)
        .where(Snapshot.project_name == project_name)
        .order_by(Snapshot.synced_at.desc())
    ).all()
    return rows
