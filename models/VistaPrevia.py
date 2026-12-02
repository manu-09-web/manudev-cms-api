from pydantic import BaseModel, Field

from models.Documento import BloqueEntrada


class PeticionVistaPrevia(BaseModel):
    title: str = Field(default="", max_length=200)
    canvas_blocks: list[BloqueEntrada] = Field(default_factory=list)


class VistaPrevia(BaseModel):
    rendered_preview_payload: str
    sync_timestamp: str
