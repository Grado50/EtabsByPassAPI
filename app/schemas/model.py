from pydantic import BaseModel


class ModelInfo(BaseModel):
    file_path: str
    is_saved: bool
    units: str


class StatusResponse(BaseModel):
    connected: bool
    model: ModelInfo | None = None
    message: str
