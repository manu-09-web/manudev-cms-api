from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from models.Plantilla import TipoDestino

FORMATO_SLUG = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"


class EstadoDocumento(str, Enum):
    BORRADOR = "BORRADOR"
    EN_REVISION = "EN_REVISION"
    PUBLICADO = "PUBLICADO"
    ARCHIVADO = "ARCHIVADO"


class TipoBloque(str, Enum):
    HEADING = "HEADING"
    PARAGRAPH = "PARAGRAPH"
    CODE = "CODE"
    IMAGE = "IMAGE"
    QUOTE = "QUOTE"
    SECTION = "SECTION"
    LIST = "LIST"
    CALLOUT = "CALLOUT"
    DIVIDER = "DIVIDER"


class BloqueEntrada(BaseModel):
    """Un bloque como lo manda la consola. Sin block_id = bloque nuevo (el sistema le pone uno)."""
    block_id: str | None = None
    block_type: TipoBloque
    order_index: int = Field(ge=1)
    content_payload: dict
    style_config: dict | None = None


class Bloque(BloqueEntrada):
    block_id: str


class Revision(BaseModel):
    report_id: str
    findings: list[dict]
    audited_at: datetime


class DocumentoNuevo(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    slug: str = Field(min_length=1, max_length=120, pattern=FORMATO_SLUG)
    content_type: TipoDestino
    template_id: str
    metadata_values: dict = Field(default_factory=dict)
    canvas_blocks: list[BloqueEntrada] = Field(min_length=1)


class DocumentoCambios(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    slug: str = Field(min_length=1, max_length=120, pattern=FORMATO_SLUG)
    template_id: str | None = None
    metadata_values: dict | None = None
    canvas_blocks: list[BloqueEntrada] = Field(min_length=1)


class Documento(BaseModel):
    document_id: str
    title: str
    slug: str
    content_type: TipoDestino
    status: EstadoDocumento
    template_id: str
    frozen_template: dict | None = None
    metadata_values: dict
    canvas_blocks: list[Bloque]
    latest_review: Revision | None = None
    updated_at: datetime
    published_at: datetime | None = None


class ResumenDocumento(BaseModel):
    """Versión corta para el listado de la consola (sin bloques)."""
    document_id: str
    title: str
    slug: str
    content_type: TipoDestino
    status: EstadoDocumento
    template_id: str
    updated_at: datetime
    published_at: datetime | None
    tags: list = Field(default_factory=list)


class ListaDeDocumentos(BaseModel):
    items: list[ResumenDocumento]
    next_cursor: str | None


class DocumentoCreado(BaseModel):
    document_id: str
    status: EstadoDocumento
    slug: str
    template_id: str
    updated_at: datetime


class DocumentoEditado(BaseModel):
    document_id: str
    status: EstadoDocumento
    updated_at: datetime
    recompilation_triggered: bool


class PeticionPublicar(BaseModel):
    override_review_warnings: bool = False


class DocumentoPublicado(BaseModel):
    document_id: str
    status: EstadoDocumento
    frozen_template: dict
    published_at: datetime
    # False = el Generador no respondió; el blog se puede reconstruir después desde el panel
    blog_rebuild_requested: bool


class DocumentoArchivado(BaseModel):
    document_id: str
    status: EstadoDocumento
    updated_at: datetime


class RevisionSolicitada(BaseModel):
    document_id: str
    status: EstadoDocumento
    latest_review: Revision | None


class DictamenRevisor(BaseModel):
    """Lo que manda el agente revisor a la ruta de callback."""
    report_id: str = Field(min_length=1)
    findings: list[dict]
    audited_at: datetime


class DictamenRecibido(BaseModel):
    document_id: str
    status: EstadoDocumento
    report_id: str
    updated_at: datetime
