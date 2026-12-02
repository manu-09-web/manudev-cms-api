import re

from config.ajustes import CMS_URL_PUBLICA
from config.errores import ErrorAPI
from config.ids import ahora, nuevo_id
from models.Documento import Bloque, Documento, EstadoDocumento, TipoBloque
from models.Revision import DictamenRevisor, Revision
from repositories.DocumentoRepository import DocumentoRepository
from repositories.RevisorRepository import RevisorRepository
from services.DocumentoService import DocumentoService

PALABRA_REPETIDA = re.compile(r"\b(\w+)\s+\1\b", re.IGNORECASE)


def texto_del_bloque(bloque: Bloque) -> str:
    contenido = bloque.content_payload
    partes = [contenido.get(c, "") for c in ("text", "title", "code", "caption")]
    partes += [str(i) for i in contenido.get("items", [])]
    return " ".join(p for p in partes if isinstance(p, str)).strip()


def revision_local(doc: Documento) -> list[dict]:
    """Revisión básica dentro del CMS, para cuando no hay agente revisor externo configurado."""
    hallazgos = []

    def anotar(bloque: Bloque, problema: str) -> None:
        hallazgos.append({"block_id": bloque.block_id, "order_index": bloque.order_index, "issue": problema})

    for bloque in doc.canvas_blocks:
        texto = texto_del_bloque(bloque)
        tipo = bloque.block_type
        if tipo not in (TipoBloque.DIVIDER, TipoBloque.IMAGE) and not texto:
            anotar(bloque, "Bloque vacío.")
        if "  " in texto and tipo != TipoBloque.CODE:
            anotar(bloque, "Tiene espacios dobles.")
        if tipo != TipoBloque.CODE and (repetida := PALABRA_REPETIDA.search(texto)):
            anotar(bloque, f"Palabra repetida: '{repetida.group(0)}'.")
        if tipo == TipoBloque.IMAGE and not bloque.content_payload.get("alt"):
            anotar(bloque, "La imagen no tiene texto alternativo (alt).")
        if tipo == TipoBloque.CODE and not bloque.content_payload.get("language"):
            anotar(bloque, "El bloque de código no dice su lenguaje.")
    if not any(b.block_type == TipoBloque.HEADING for b in doc.canvas_blocks):
        hallazgos.append({"block_id": None, "order_index": None, "issue": "El documento no tiene encabezados."})
    return hallazgos


class RevisionService:

    def __init__(self, documentos: DocumentoService | None = None, repositorio: DocumentoRepository | None = None,
                 revisor: RevisorRepository | None = None):
        self.documentos = documentos or DocumentoService()
        self.repositorio = repositorio or DocumentoRepository()
        self.revisor = revisor or RevisorRepository()

    def solicitar(self, document_id: str) -> tuple[Documento, bool]:
        """Devuelve el documento y si el dictamen ya está listo (True) o llegará después (False)."""
        doc = self.documentos.obtener(document_id)
        if doc.status != EstadoDocumento.BORRADOR:
            raise ErrorAPI(409, "estado_no_revisable",
                           f"Solo se manda a revisión un BORRADOR (está en {doc.status.value}).")
        if not any(texto_del_bloque(b) for b in doc.canvas_blocks):
            raise ErrorAPI(422, "sin_texto", "El documento no tiene texto que revisar.")

        if self.revisor.hay_agente():
            en_revision = doc.model_copy(update={"status": EstadoDocumento.EN_REVISION,
                                                 "latest_review": None, "updated_at": ahora()})
            url_de_regreso = f"{CMS_URL_PUBLICA}/api/v1/documents/{document_id}/review-report"
            self.revisor.solicitar(doc.model_dump(mode="json"), url_de_regreso)
            self.repositorio.guardar(en_revision)
            return en_revision, False

        momento = ahora()
        revision = Revision(report_id=nuevo_id(), findings=revision_local(doc), audited_at=momento)
        en_revision = doc.model_copy(update={"status": EstadoDocumento.EN_REVISION,
                                             "latest_review": revision, "updated_at": momento})
        self.repositorio.guardar(en_revision)
        return en_revision, True

    def recibir_dictamen(self, document_id: str, dictamen: DictamenRevisor) -> Documento:
        doc = self.documentos.obtener(document_id)
        if doc.status != EstadoDocumento.EN_REVISION:
            raise ErrorAPI(409, "no_esta_en_revision", "El documento ya no está EN_REVISION.")
        actualizado = doc.model_copy(update={"latest_review": Revision(**dictamen.model_dump()),
                                             "updated_at": ahora()})
        self.repositorio.guardar(actualizado)
        return actualizado
