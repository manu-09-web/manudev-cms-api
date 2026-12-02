"""Pública (sin token) para que un monitor pueda revisarla. No es una entidad: no tiene service ni repository."""
from fastapi import APIRouter
from pydantic import BaseModel

from config import basedatos
from config.errores import respuesta_error

router = APIRouter(prefix="/api/v1/disponibilidad", tags=["Disponibilidad"])


class Disponibilidad(BaseModel):
    estado: str
    base_de_datos: str


@router.get("", response_model=Disponibilidad, summary="Estado de la API y de PostgreSQL (sin token)")
def disponibilidad():
    if basedatos.responde():
        return {"estado": "ok", "base_de_datos": "ok"}
    return respuesta_error(503, "base_de_datos_no_disponible", "No se pudo conectar con PostgreSQL.")
