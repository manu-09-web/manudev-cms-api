"""Peticiones a la API de Métricas (la única fuente de verdad de las visitas)."""
from datetime import datetime

import httpx

from config.ajustes import METRICAS_SITIO, METRICAS_URL
from config.errores import ErrorAPI

TIEMPO_LIMITE = 15


class MetricasRepository:

    def _pedir(self, ruta: str, parametros: dict) -> dict:
        try:
            respuesta = httpx.get(f"{METRICAS_URL}{ruta}", params=parametros, timeout=TIEMPO_LIMITE)
        except httpx.TimeoutException:
            raise ErrorAPI(504, "metricas_sin_respuesta", f"Métricas no respondió en {TIEMPO_LIMITE} s.")
        except httpx.HTTPError:
            raise ErrorAPI(503, "metricas_no_disponible", f"No se pudo conectar con Métricas ({METRICAS_URL}).")
        if respuesta.status_code >= 400:
            raise ErrorAPI(502, "metricas_error", f"Métricas respondió {respuesta.status_code}: {respuesta.text[:200]}")
        return respuesta.json()

    def de_entrada(self, slug: str, desde: datetime | None, hasta: datetime | None) -> dict:
        parametros = {}
        if desde:
            parametros["date_from"] = desde.isoformat()
        if hasta:
            parametros["date_to"] = hasta.isoformat()
        return self._pedir(f"/api/v1/documents/{slug}/metrics", parametros)

    def resumen_del_blog(self, dias: int) -> dict:
        return self._pedir(f"/api/v1/sites/{METRICAS_SITIO}/summary", {"days": dias})
