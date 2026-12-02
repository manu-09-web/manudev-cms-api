from uuid import UUID

from psycopg.types.json import Jsonb

from config.basedatos import conexion
from models.Documento import Documento, ResumenDocumento

COLUMNAS = ("document_id, slug, title, content_type, status, template_id, frozen_template, "
            "metadata_values, canvas_blocks, latest_review, updated_at, published_at")
COLUMNAS_RESUMEN = ("document_id, slug, title, content_type, status, template_id, updated_at, published_at, "
                    "COALESCE(metadata_values -> 'tags', '[]'::jsonb) AS tags")


def _ids_a_texto(fila: dict) -> dict:
    return {**fila, "document_id": str(fila["document_id"]), "template_id": str(fila["template_id"])}


def _valores(doc: Documento) -> tuple:
    datos = doc.model_dump(mode="json")
    return (doc.slug, doc.title, doc.content_type.value, doc.status.value, UUID(doc.template_id),
            Jsonb(datos["frozen_template"]) if doc.frozen_template is not None else None,
            Jsonb(datos["metadata_values"]), Jsonb(datos["canvas_blocks"]),
            Jsonb(datos["latest_review"]) if doc.latest_review is not None else None,
            doc.updated_at, doc.published_at)


class DocumentoRepository:

    def crear(self, doc: Documento) -> None:
        with conexion() as con:
            con.execute(f"INSERT INTO documentos ({COLUMNAS}) VALUES "
                        "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        (UUID(doc.document_id), *_valores(doc)))

    def guardar(self, doc: Documento) -> None:
        with conexion() as con:
            con.execute(
                "UPDATE documentos SET slug = %s, title = %s, content_type = %s, status = %s, template_id = %s, "
                "frozen_template = %s, metadata_values = %s, canvas_blocks = %s, latest_review = %s, "
                "updated_at = %s, published_at = %s WHERE document_id = %s",
                (*_valores(doc), UUID(doc.document_id)))

    def obtener(self, document_id: str) -> Documento | None:
        with conexion() as con:
            fila = con.execute(f"SELECT {COLUMNAS} FROM documentos WHERE document_id = %s",
                               (UUID(document_id),)).fetchone()
        return Documento(**_ids_a_texto(fila)) if fila else None

    def obtener_por_slug(self, slug: str) -> Documento | None:
        with conexion() as con:
            fila = con.execute(f"SELECT {COLUMNAS} FROM documentos WHERE slug = %s", (slug,)).fetchone()
        return Documento(**_ids_a_texto(fila)) if fila else None

    def listar(self, status: str | None, content_type: str | None, cursor: str | None, limite: int,
               buscar: str | None = None, etiqueta: str | None = None) -> list[ResumenDocumento]:
        condiciones, valores = [], []
        if buscar:
            condiciones.append("(title ILIKE %s OR slug ILIKE %s)")
            valores += [f"%{buscar}%", f"%{buscar}%"]
        if etiqueta:
            # ? = "la lista de tags contiene este texto"
            condiciones.append("metadata_values -> 'tags' ? %s")
            valores.append(etiqueta)
        if status:
            condiciones.append("status = %s")
            valores.append(status)
        if content_type:
            condiciones.append("content_type = %s")
            valores.append(content_type)
        if cursor:
            condiciones.append("document_id > %s")
            valores.append(UUID(cursor))
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        with conexion() as con:
            filas = con.execute(f"SELECT {COLUMNAS_RESUMEN} FROM documentos {donde} ORDER BY document_id LIMIT %s",
                                (*valores, limite)).fetchall()
        return [ResumenDocumento(**_ids_a_texto(f)) for f in filas]

    def eliminar(self, document_id: str) -> None:
        with conexion() as con:
            con.execute("DELETE FROM documentos WHERE document_id = %s", (UUID(document_id),))
