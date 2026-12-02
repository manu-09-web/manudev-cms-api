from datetime import datetime

from pydantic import BaseModel


class Construccion(BaseModel):
    """Estado de la última vez que el Generador armó y subió el blog."""
    build_id: str
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    url: str | None = None
    pages: int | None = None
    error: str | None = None
