from config.errores import ErrorAPI
from config.ids import ahora, es_uuid, nuevo_id
from models.Documento import (Bloque, BloqueEntrada, Documento, DocumentoCambios, DocumentoNuevo,
                              EstadoDocumento, ListaDeDocumentos)
from models.Plantilla import Plantilla, TipoCampo
from repositories.DocumentoRepository import DocumentoRepository
from repositories.GeneradorRepository import GeneradorRepository
from services.PlantillaService import PlantillaService, validar_paginacion

# Qué tipo de Python acepta cada expected_type del metadata_contract
TIPOS_PYTHON = {
    TipoCampo.STRING: (str,),
    TipoCampo.INT: (int,),
    TipoCampo.FLOAT: (int, float),
    TipoCampo.BOOLEAN: (bool,),
    TipoCampo.LIST: (list,),
}


def preparar_bloques(bloques: list[BloqueEntrada]) -> list[Bloque]:
    """Ordena los bloques, revisa que order_index sea 1, 2, 3... sin huecos y da id a los nuevos."""
    ordenados = sorted(bloques, key=lambda b: b.order_index)
    if [b.order_index for b in ordenados] != list(range(1, len(ordenados) + 1)):
        raise ErrorAPI(422, "orden_invalido", "order_index debe ir de 1 a N, sin repetirse ni saltarse números.")
    ids = [b.block_id for b in ordenados if b.block_id]
    if len(ids) != len(set(ids)):
        raise ErrorAPI(422, "bloque_repetido", "Hay dos bloques con el mismo block_id.")
    return [Bloque(**{**b.model_dump(), "block_id": b.block_id or nuevo_id()}) for b in ordenados]


def validar_tipos(metadata: dict, contrato: list) -> None:
    for regla in contrato:
        clave, tipo = regla["field_key"], TipoCampo(regla["expected_type"])
        if clave not in metadata:
            continue
        valor = metadata[clave]
        # En Python True es un int: se revisa aparte para que un booleano no pase como número
        es_bool = isinstance(valor, bool)
        if not isinstance(valor, TIPOS_PYTHON[tipo]) or (es_bool and tipo != TipoCampo.BOOLEAN):
            raise ErrorAPI(422, "metadato_invalido", f"'{clave}' debe ser de tipo {tipo.value}.")


def validar_completos(metadata: dict, contrato: list) -> None:
    faltan = [r["field_key"] for r in contrato
              if r["is_required"] and metadata.get(r["field_key"]) in (None, "", [])]
    if faltan:
        raise ErrorAPI(422, "metadatos_incompletos", f"Faltan metadatos obligatorios: {', '.join(faltan)}.")


def contrato_de(plantilla: Plantilla) -> list:
    return plantilla.model_dump(mode="json")["metadata_contract"]


def pedir_reconstruccion(generador: GeneradorRepository) -> bool:
    """Pide al Generador que vuelva a armar el blog. Si no responde, el cambio en el CMS no se pierde:
    el blog se puede reconstruir después desde "Publicar blog" en el panel."""
    try:
        generador.construir_blog()
        return True
    except ErrorAPI:
        return False


class DocumentoService:

    def __init__(self, repositorio: DocumentoRepository | None = None,
                 plantillas: PlantillaService | None = None, generador: GeneradorRepository | None = None):
        self.repositorio = repositorio or DocumentoRepository()
        self.plantillas = plantillas or PlantillaService()
        self.generador = generador or GeneradorRepository()

    def obtener(self, document_id: str) -> Documento:
        doc = self.repositorio.obtener(document_id) if es_uuid(document_id) else None
        if doc is None:
            raise ErrorAPI(404, "documento_no_encontrado", f"No existe el documento '{document_id}'.")
        return doc

    def _plantilla_compatible(self, template_id: str, content_type: str) -> Plantilla:
        plantilla = self.plantillas.repositorio.obtener(template_id) if es_uuid(template_id) else None
        if plantilla is None:
            raise ErrorAPI(422, "plantilla_no_encontrada", f"No existe la plantilla '{template_id}'.")
        if plantilla.target_type.value != content_type:
            raise ErrorAPI(422, "plantilla_incompatible",
                           f"La plantilla es para {plantilla.target_type.value} y el documento es {content_type}.")
        return plantilla

    def _slug_libre(self, slug: str, document_id: str | None = None) -> None:
        otro = self.repositorio.obtener_por_slug(slug)
        if otro and otro.document_id != document_id:
            raise ErrorAPI(409, "slug_duplicado", f"Ya existe un documento con el slug '{slug}'.")

    def crear(self, datos: DocumentoNuevo) -> Documento:
        self._slug_libre(datos.slug)
        plantilla = self._plantilla_compatible(datos.template_id, datos.content_type.value)
        validar_tipos(datos.metadata_values, contrato_de(plantilla))
        doc = Documento(
            document_id=nuevo_id(), title=datos.title, slug=datos.slug, content_type=datos.content_type,
            status=EstadoDocumento.BORRADOR, template_id=plantilla.template_id,
            metadata_values=datos.metadata_values, canvas_blocks=preparar_bloques(datos.canvas_blocks),
            updated_at=ahora(),
        )
        self.repositorio.crear(doc)
        return doc

    def listar(self, status: str | None, content_type: str | None, cursor: str | None, limite: int,
               buscar: str | None = None, etiqueta: str | None = None) -> ListaDeDocumentos:
        validar_paginacion(cursor, limite)
        docs = self.repositorio.listar(status, content_type, cursor, limite + 1, buscar, etiqueta)
        hay_mas = len(docs) > limite
        docs = docs[:limite]
        return ListaDeDocumentos(items=docs, next_cursor=docs[-1].document_id if hay_mas else None)

    def editar(self, document_id: str, cambios: DocumentoCambios) -> tuple[Documento, bool]:
        """Devuelve el documento y si se pidió reconstruir el blog (solo pasa si ya estaba publicado)."""
        doc = self.obtener(document_id)
        if doc.status == EstadoDocumento.ARCHIVADO:
            raise ErrorAPI(409, "documento_archivado", "Un documento archivado ya no se puede editar.")
        metadata = cambios.metadata_values if cambios.metadata_values is not None else doc.metadata_values
        bloques = preparar_bloques(cambios.canvas_blocks)

        if doc.status == EstadoDocumento.PUBLICADO:
            congelada = doc.frozen_template or {}
            if not congelada.get("allow_published_edit"):
                raise ErrorAPI(409, "publicacion_bloqueada",
                               "Su plantilla no permite editar después de publicar (allow_published_edit = false).")
            if cambios.template_id is not None and cambios.template_id != doc.template_id:
                raise ErrorAPI(409, "plantilla_congelada", "Un documento publicado ya no puede cambiar de plantilla.")
            if cambios.slug != doc.slug:
                raise ErrorAPI(409, "slug_congelado", "Un documento publicado ya no puede cambiar su slug (su URL).")
            validar_tipos(metadata, congelada["metadata_contract"])
            validar_completos(metadata, congelada["metadata_contract"])
            editado = doc.model_copy(update={"title": cambios.title, "metadata_values": metadata,
                                             "canvas_blocks": bloques, "updated_at": ahora()})
            self.repositorio.guardar(editado)
            return editado, pedir_reconstruccion(self.generador)

        self._slug_libre(cambios.slug, document_id)
        template_id = cambios.template_id or doc.template_id
        plantilla = self._plantilla_compatible(template_id, doc.content_type.value)
        validar_tipos(metadata, contrato_de(plantilla))
        editado = doc.model_copy(update={
            "title": cambios.title, "slug": cambios.slug, "template_id": template_id,
            "metadata_values": metadata, "canvas_blocks": bloques, "updated_at": ahora(),
            # Editar un documento en revisión lo regresa a borrador (hay que volver a pedir revisión)
            "status": EstadoDocumento.BORRADOR,
        })
        self.repositorio.guardar(editado)
        return editado, False

    def eliminar(self, document_id: str) -> None:
        doc = self.obtener(document_id)
        if doc.status in (EstadoDocumento.PUBLICADO, EstadoDocumento.ARCHIVADO):
            raise ErrorAPI(409, "borrado_prohibido",
                           "Un documento publicado o archivado no se puede borrar; se archiva.")
        self.repositorio.eliminar(document_id)

    def duplicar(self, document_id: str) -> Documento:
        """Copia cualquier documento (incluso publicado o archivado) como un borrador nuevo."""
        original = self.obtener(document_id)
        slug, n = f"{original.slug}-copia", 2
        while self.repositorio.obtener_por_slug(slug):
            slug, n = f"{original.slug}-copia-{n}", n + 1
        plantilla = self.plantillas.repositorio.obtener(original.template_id)
        if plantilla is None:
            raise ErrorAPI(422, "plantilla_no_encontrada",
                           "La plantilla del original ya no existe; crea el documento con otra plantilla.")
        copia = Documento(
            document_id=nuevo_id(), title=f"{original.title} (copia)"[:200], slug=slug,
            content_type=original.content_type, status=EstadoDocumento.BORRADOR, template_id=plantilla.template_id,
            metadata_values=original.metadata_values,
            canvas_blocks=[b.model_copy(update={"block_id": nuevo_id()}) for b in original.canvas_blocks],
            updated_at=ahora(),
        )
        self.repositorio.crear(copia)
        return copia
