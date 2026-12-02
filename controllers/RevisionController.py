from fastapi import APIRouter, Depends, Header

from config.respuestas import responder
from config.seguridad import verificar_token
from models.Documento import DictamenRecibido, RevisionSolicitada
from models.Revision import DictamenRevisor
from services.IdempotenciaService import IdempotenciaService
from services.RevisionService import RevisionService

router = APIRouter(prefix="/api/v1/documents", tags=["Revisión"], dependencies=[Depends(verificar_token)])
servicio = RevisionService()
idempotencia = IdempotenciaService()


@router.post("/{document_id}/submit-review", response_model=RevisionSolicitada,
             summary="9. Mandar a revisión del agente")
def solicitar_revision(document_id: str, idempotency_key: str | None = Header(None)):
    def accion():
        doc, listo = servicio.solicitar(document_id)
        cuerpo = RevisionSolicitada(document_id=doc.document_id, status=doc.status, latest_review=doc.latest_review)
        # 202 = el agente externo mandará su dictamen después
        return (200 if listo else 202), cuerpo.model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, f"POST /documents/{document_id}/submit-review", None, 1, accion))


@router.post("/{document_id}/review-report", response_model=DictamenRecibido,
             summary="10. Dictamen del agente revisor (callback)")
def recibir_dictamen(document_id: str, dictamen: DictamenRevisor, idempotency_key: str | None = Header(None)):
    def accion():
        doc = servicio.recibir_dictamen(document_id, dictamen)
        cuerpo = DictamenRecibido(document_id=doc.document_id, status=doc.status,
                                  report_id=dictamen.report_id, updated_at=doc.updated_at)
        return 200, cuerpo.model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, f"POST /documents/{document_id}/review-report",
                                 dictamen.model_dump(mode="json"), 24, accion))
