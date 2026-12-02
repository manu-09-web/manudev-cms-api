from config.errores import ErrorAPI
from config.ids import ahora
from models.Documento import Documento, EstadoDocumento
from repositories.DocumentoRepository import DocumentoRepository
from repositories.GeneradorRepository import GeneradorRepository
from services.DocumentoService import (DocumentoService, contrato_de, pedir_reconstruccion, validar_completos,
                                      validar_tipos)
from services.PlantillaService import PlantillaService


class PublicacionService:

    def __init__(self, documentos: DocumentoService | None = None, plantillas: PlantillaService | None = None,
                 repositorio: DocumentoRepository | None = None, generador: GeneradorRepository | None = None):
        self.documentos = documentos or DocumentoService()
        self.plantillas = plantillas or PlantillaService()
        self.repositorio = repositorio or DocumentoRepository()
        self.generador = generador or GeneradorRepository()

    def publicar(self, document_id: str, ignorar_observaciones: bool) -> tuple[Documento, bool]:
        """Devuelve el documento publicado y si el Generador aceptó reconstruir el blog."""
        doc = self.documentos.obtener(document_id)
        if doc.status not in (EstadoDocumento.BORRADOR, EstadoDocumento.EN_REVISION):
            raise ErrorAPI(409, "estado_no_publicable",
                           f"Solo se publica desde BORRADOR o EN_REVISION (está en {doc.status.value}).")
        plantilla = self.plantillas.obtener(doc.template_id)
        validar_tipos(doc.metadata_values, contrato_de(plantilla))
        validar_completos(doc.metadata_values, contrato_de(plantilla))
        if doc.latest_review and doc.latest_review.findings and not ignorar_observaciones:
            raise ErrorAPI(409, "revision_con_observaciones",
                           f"La revisión tiene {len(doc.latest_review.findings)} observaciones. "
                           "Corrígelas o manda override_review_warnings = true.")

        momento = ahora()
        # Copia congelada de la plantilla: si la plantilla cambia o se borra, el publicado no se entera
        congelada = {
            "template_id": plantilla.template_id,
            "name": plantilla.name,
            "layout_structure": plantilla.layout_structure,
            "metadata_contract": contrato_de(plantilla),
            "allow_published_edit": plantilla.allow_published_edit,
        }
        publicado = doc.model_copy(update={"status": EstadoDocumento.PUBLICADO, "frozen_template": congelada,
                                           "published_at": momento, "updated_at": momento})
        self.repositorio.guardar(publicado)
        return publicado, pedir_reconstruccion(self.generador)

    def archivar(self, document_id: str) -> Documento:
        doc = self.documentos.obtener(document_id)
        if doc.status != EstadoDocumento.PUBLICADO:
            raise ErrorAPI(409, "solo_publicados",
                           "Solo se archiva un documento PUBLICADO (un borrador se elimina con DELETE).")
        archivado = doc.model_copy(update={"status": EstadoDocumento.ARCHIVADO, "updated_at": ahora()})
        self.repositorio.guardar(archivado)
        # El blog se vuelve a armar para que la entrada archivada desaparezca
        pedir_reconstruccion(self.generador)
        return archivado
