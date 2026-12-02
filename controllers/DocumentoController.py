from fastapi import APIRouter, Depends, Header, Response
from fastapi.responses import JSONResponse

from config.respuestas import responder
from config.seguridad import verificar_token
from models.Documento import (Documento, DocumentoCambios, DocumentoCreado, DocumentoEditado, DocumentoNuevo,
                              EstadoDocumento, ListaDeDocumentos)
from models.Plantilla import TipoDestino
from services.DocumentoService import DocumentoService
from services.IdempotenciaService import IdempotenciaService

router = APIRouter(prefix="/api/v1/documents", tags=["Documentos"], dependencies=[Depends(verificar_token)])
servicio = DocumentoService()
idempotencia = IdempotenciaService()


@router.post("", response_model=DocumentoCreado, status_code=201, summary="5. Crear documento en borrador")
def crear_documento(datos: DocumentoNuevo, idempotency_key: str | None = Header(None)):
    def accion():
        doc = servicio.crear(datos)
        return 201, DocumentoCreado(**doc.model_dump()).model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, "POST /documents", datos.model_dump(mode="json"), 24, accion))


@router.get("", response_model=ListaDeDocumentos, summary="Listar documentos (extra para la consola)")
def listar_documentos(status: EstadoDocumento | None = None, content_type: TipoDestino | None = None,
                      cursor: str | None = None, limit: int = 20, q: str | None = None, tag: str | None = None):
    return servicio.listar(status.value if status else None, content_type.value if content_type else None,
                           cursor, limit, q, tag)


@router.get("/{document_id}", response_model=Documento, summary="6. Obtener un documento")
def obtener_documento(document_id: str):
    return servicio.obtener(document_id)


@router.put("/{document_id}", response_model=DocumentoEditado, summary="7. Editar lienzo y metadatos")
def editar_documento(document_id: str, cambios: DocumentoCambios):
    doc, reconstruyendo = servicio.editar(document_id, cambios)
    cuerpo = DocumentoEditado(document_id=doc.document_id, status=doc.status, updated_at=doc.updated_at,
                              recompilation_triggered=reconstruyendo)
    # 202 = el Generador está armando de nuevo el blog con la versión editada
    return JSONResponse(status_code=202 if reconstruyendo else 200, content=cuerpo.model_dump(mode="json"))


@router.delete("/{document_id}", status_code=204, summary="13. Eliminar un borrador")
def eliminar_documento(document_id: str):
    servicio.eliminar(document_id)
    return Response(status_code=204)


@router.post("/{document_id}/duplicate", response_model=DocumentoCreado, status_code=201,
             summary="Duplicar como borrador nuevo (extra para la consola)")
def duplicar_documento(document_id: str):
    return DocumentoCreado(**servicio.duplicar(document_id).model_dump())
