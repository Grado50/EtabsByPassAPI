from fastapi import APIRouter
from app.services.etabs import get_sap_model, etabs_lock
from app.schemas.model import StatusResponse, ModelInfo

router = APIRouter(prefix="/status", tags=["status"])

UNITS_MAP = {
    1: "lb-in-F", 2: "lb-ft-F", 3: "kip-in-F", 4: "kip-ft-F",
    5: "kN-mm-C", 6: "kN-m-C", 7: "kgf-mm-C", 8: "kgf-m-C",
    9: "N-mm-C", 10: "N-m-C", 11: "Ton-mm-C", 12: "Ton-m-C",
    13: "kN-cm-C", 14: "kgf-cm-C", 15: "N-cm-C", 16: "Ton-cm-C",
}


@router.get("", response_model=StatusResponse)
def get_status():
    with etabs_lock:
        sap = get_sap_model()
        file_path = sap.GetModelFilename(False)
        is_saved = sap.GetModelIsLocked()
        units_code = sap.GetPresentUnits()
        units = UNITS_MAP.get(units_code, f"code:{units_code}")

    return StatusResponse(
        connected=True,
        model=ModelInfo(
            file_path=file_path,
            is_saved=is_saved,
            units=units,
        ),
        message="ETABS conectado",
    )
