"""Pública (sin token) para que un monitor pueda revisar que la API y la base de datos responden."""
from fastapi import APIRouter

from models.Disponibilidad import Disponibilidad
from services.DisponibilidadService import DisponibilidadService

router = APIRouter(prefix="/api/v1/disponibilidad", tags=["Disponibilidad"])
servicio = DisponibilidadService()


@router.get("", response_model=Disponibilidad, summary="Estado de la API y de PostgreSQL (sin token)")
def disponibilidad():
    return servicio.revisar()
