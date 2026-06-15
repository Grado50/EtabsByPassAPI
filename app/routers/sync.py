from fastapi import APIRouter
from app.services.snapshot import run_sync

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("", summary="Lee el modelo abierto en ETABS y lo persiste en SQLite")
def sync_model():
    """Dispara el fetch completo. ETABS debe estar abierto.
    Puede tardar varios segundos en modelos grandes."""
    return run_sync()
