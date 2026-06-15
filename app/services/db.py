from sqlmodel import SQLModel, create_engine, Session, select
from fastapi import HTTPException
from sqlalchemy import event
from app.models.tables import Snapshot

DATABASE_URL = "sqlite:///etabs_data.db"
engine = create_engine(DATABASE_URL, echo=False)


@event.listens_for(engine, "connect")
def _set_wal_mode(dbapi_conn, _):
    """WAL permite lecturas concurrentes mientras el sync escribe."""
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.close()


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


def resolve_snapshot_id(
    session: Session,
    project: str | None,
    snapshot_id: int | None,
) -> int:
    """Devuelve el snapshot_id a usar según los parámetros de la request.

    Prioridad: snapshot_id explícito > proyecto > más reciente global.
    """
    if snapshot_id is not None:
        return snapshot_id

    query = select(Snapshot.id).order_by(Snapshot.synced_at.desc())
    if project:
        query = query.where(Snapshot.project_name == project)

    result = session.exec(query).first()
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="No hay snapshots disponibles. Ejecuta POST /sync con ETABS abierto.",
        )
    return result
