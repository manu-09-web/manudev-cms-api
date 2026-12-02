from datetime import datetime

from pydantic import BaseModel, Field


class Revision(BaseModel):
    """El dictamen del agente revisor (ReviewReport en la especificación)."""
    report_id: str
    findings: list[dict]
    audited_at: datetime


class DictamenRevisor(BaseModel):
    """Lo que manda el agente revisor a la ruta de callback."""
    report_id: str = Field(min_length=1)
    findings: list[dict]
    audited_at: datetime
