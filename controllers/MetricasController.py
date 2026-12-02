from datetime import datetime

from fastapi import APIRouter, Depends

from config.seguridad import verificar_token
from models.Metricas import MetricasDeDocumento
from services.MetricasService import MetricasService

router = APIRouter(prefix="/api/v1/documents", tags=["Métricas"], dependencies=[Depends(verificar_token)])
servicio = MetricasService()


@router.get("/{document_id}/metrics", response_model=MetricasDeDocumento,
            summary="14. Métricas del documento (pasamanos a la API de Métricas)")
def metricas_del_documento(document_id: str, date_from: datetime | None = None, date_to: datetime | None = None):
    return servicio.de_documento(document_id, date_from, date_to)
