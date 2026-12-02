from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TipoDestino(str, Enum):
    DEV_BLOG = "DEV_BLOG"
    DEV_DOC = "DEV_DOC"
    LANDING_CV = "LANDING_CV"


class TipoCampo(str, Enum):
    STRING = "STRING"
    INT = "INT"
    FLOAT = "FLOAT"
    BOOLEAN = "BOOLEAN"
    LIST = "LIST"


class ReglaMetadato(BaseModel):
    field_key: str = Field(min_length=1, max_length=60)
    expected_type: TipoCampo
    is_required: bool


class PlantillaNueva(BaseModel):
    """Lo que entra al crear (POST)."""
    name: str = Field(min_length=3, max_length=80)
    description: str = Field(default="", max_length=300)
    target_type: TipoDestino
    is_default: bool = False
    allow_published_edit: bool
    metadata_contract: list[ReglaMetadato] = Field(min_length=1)
    layout_structure: dict


class PlantillaCambios(BaseModel):
    """Lo que entra al actualizar (PUT).
    target_type y allow_published_edit son inmutables: si llegan distintos se responde 409."""
    name: str = Field(min_length=3, max_length=80)
    description: str = Field(default="", max_length=300)
    is_default: bool
    metadata_contract: list[ReglaMetadato] = Field(min_length=1)
    layout_structure: dict
    target_type: TipoDestino | None = None
    allow_published_edit: bool | None = None


class Plantilla(PlantillaNueva):
    """La plantilla completa, como se guarda y se devuelve."""
    template_id: str
    created_at: datetime


class PlantillaCreada(BaseModel):
    template_id: str
    name: str
    description: str
    target_type: TipoDestino
    is_default: bool
    allow_published_edit: bool
    created_at: datetime


class ListaDePlantillas(BaseModel):
    items: list[Plantilla]
    next_cursor: str | None


class PlantillaActualizada(BaseModel):
    template_id: str
    name: str
    description: str
    is_default: bool
    metadata_contract: list[ReglaMetadato]
    layout_structure: dict


class PlantillaEliminada(BaseModel):
    deleted_template_id: str
    reassigned_drafts_count: int
    active_fallback_template_id: str


class Preset(BaseModel):
    """Plantilla de ejemplo lista para crear con un clic."""
    key: str
    name: str
    description: str
    layout_structure: dict
    metadata_contract: list[ReglaMetadato]


class PeticionCss(BaseModel):
    layout_structure: dict
