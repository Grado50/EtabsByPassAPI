import threading
import comtypes
import comtypes.client
from fastapi import HTTPException
from app.services.etabs_oapi import SapModel

_lock = threading.Lock()


def get_sap_model() -> SapModel:
    """Adjunta al proceso ETABS activo y devuelve SapModel. Thread-safe via lock global."""
    try:
        # COM debe inicializarse en cada thread que lo use.
        # comtypes.CoInitialize() usa ref-counting, es seguro llamarlo múltiples veces
        # en el mismo thread.
        comtypes.CoInitialize()
        helper = comtypes.client.CreateObject("ETABSv1.Helper")
        helper = helper.QueryInterface(comtypes.gen.ETABSv1.cHelper)
        etabs = helper.GetObject("CSI.ETABS.API.ETABSObject")
        return etabs.SapModel
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"No se puede conectar a ETABS. Asegúrate de que esté abierto. ({exc})",
        )


# Cada endpoint que toque el COM debe adquirir este lock para evitar
# condiciones de carrera — ETABS COM no es thread-safe.
etabs_lock = _lock
