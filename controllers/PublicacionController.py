from fastapi import APIRouter, Depends, Header

from config.respuestas import responder
from config.seguridad import verificar_token
from models.Documento import DocumentoArchivado, DocumentoPublicado, PeticionPublicar
from services.IdempotenciaService import IdempotenciaService
from services.PublicacionService import PublicacionService

router = APIRouter(prefix="/api/v1/documents", tags=["Publicación"], dependencies=[Depends(verificar_token)])
servicio = PublicacionService()
idempotencia = IdempotenciaService()


@router.post("/{document_id}/publish", response_model=DocumentoPublicado,
             summary="11. Publicar y mandar al generador")
def publicar_documento(document_id: str, peticion: PeticionPublicar | None = None,
                       idempotency_key: str | None = Header(None)):
    peticion = peticion or PeticionPublicar()

    def accion():
        doc, reconstruyendo = servicio.publicar(document_id, peticion.override_review_warnings)
        cuerpo = DocumentoPublicado(document_id=doc.document_id, status=doc.status, frozen_template=doc.frozen_template,
                                    published_at=doc.published_at, blog_rebuild_requested=reconstruyendo)
        # 202 = publicado; el Generador está armando el blog en segundo plano
        return (202 if reconstruyendo else 200), cuerpo.model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, f"POST /documents/{document_id}/publish",
                                 peticion.model_dump(), 24, accion))


@router.post("/{document_id}/archive", response_model=DocumentoArchivado, summary="12. Archivar una publicación")
def archivar_documento(document_id: str, idempotency_key: str | None = Header(None)):
    def accion():
        doc = servicio.archivar(document_id)
        return 200, DocumentoArchivado(**doc.model_dump()).model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, f"POST /documents/{document_id}/archive", None, 24, accion))
