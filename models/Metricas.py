from datetime import datetime

from pydantic import BaseModel


class MetricasDeDocumento(BaseModel):
    """Lo que devuelve el pasamanos de métricas.
    Los campos que la API de Métricas todavía no mide llegan en null: no se inventan."""
    document_id: str
    metric_reference_id: str
    desde: datetime
    hasta: datetime
    views_total: int
    unique_visitors: int
    avg_dwell_time_sec: int | None = None
    bounce_rate_bp: int | None = None
    conversion_rate_bp: int | None = None
    ad_impressions: int | None = None
    post_lifecycle_stage: str | None = None
