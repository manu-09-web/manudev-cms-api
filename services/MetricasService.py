from datetime import datetime

from config.errores import ErrorAPI
from models.Documento import EstadoDocumento
from models.Metricas import MetricasDeDocumento
from repositories.MetricasRepository import MetricasRepository
from services.DocumentoService import DocumentoService


class MetricasService:

    def __init__(self, documentos: DocumentoService | None = None, repositorio: MetricasRepository | None = None):
        self.documentos = documentos or DocumentoService()
        self.repositorio = repositorio or MetricasRepository()

    def de_documento(self, document_id: str, desde: datetime | None, hasta: datetime | None) -> MetricasDeDocumento:
        doc = self.documentos.obtener(document_id)
        if doc.status in (EstadoDocumento.BORRADOR, EstadoDocumento.EN_REVISION):
            raise ErrorAPI(409, "sin_metricas", "Solo los documentos publicados (o archivados) tienen métricas.")
        if desde and hasta and desde >= hasta:
            raise ErrorAPI(422, "rango_invalido", "date_from debe ser anterior a date_to.")

        # Pasamanos: no se guarda nada; Métricas busca las visitas por el slug
        datos = self.repositorio.de_entrada(doc.slug, desde, hasta)
        return MetricasDeDocumento(
            document_id=doc.document_id,
            metric_reference_id=f"{datos.get('sitio', 'blog')}:{datos.get('ruta', doc.slug)}",
            desde=datos["desde"],
            hasta=datos["hasta"],
            views_total=datos["views_total"],
            unique_visitors=datos["unique_visitors"],
            avg_dwell_time_sec=datos.get("avg_dwell_time_sec"),
            bounce_rate_bp=datos.get("bounce_rate_bp"),
            conversion_rate_bp=datos.get("conversion_rate_bp"),
            ad_impressions=datos.get("ad_impressions"),
            post_lifecycle_stage=datos.get("post_lifecycle_stage"),
        )

    def resumen_del_blog(self, dias: int) -> dict:
        if not 1 <= dias <= 365:
            raise ErrorAPI(422, "parametro_invalido", "days debe estar entre 1 y 365.")
        return self.repositorio.resumen_del_blog(dias)
