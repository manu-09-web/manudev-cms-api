"""Peticiones al Generador: él lee lo publicado en este CMS, arma el blog y lo sube a Vercel."""
import httpx

from config.ajustes import GENERADOR_TOKEN, GENERADOR_URL, TIEMPO_GENERADOR
from config.errores import ErrorAPI
from models.Construccion import Construccion


class GeneradorRepository:

    def _pedir(self, metodo: str, ruta: str) -> httpx.Response:
        try:
            respuesta = httpx.request(metodo, f"{GENERADOR_URL}{ruta}", timeout=TIEMPO_GENERADOR,
                                      headers={"Authorization": f"Bearer {GENERADOR_TOKEN}"})
        except httpx.TimeoutException:
            raise ErrorAPI(504, "generador_sin_respuesta",
                           f"El generador no respondió en {TIEMPO_GENERADOR} s (puede estar despertando). Reintenta.")
        except httpx.HTTPError:
            raise ErrorAPI(503, "generador_no_disponible", f"No se pudo conectar con el generador ({GENERADOR_URL}).")
        if respuesta.status_code >= 400:
            raise ErrorAPI(502, "generador_error",
                           f"El generador respondió {respuesta.status_code}: {respuesta.text[:200]}")
        return respuesta

    def construir_blog(self) -> Construccion:
        """Pide armar el blog completo. El generador trabaja en segundo plano y contesta al momento (202)."""
        return Construccion(**self._pedir("POST", "/api/v1/sites/build").json())

    def ultima_construccion(self) -> Construccion | None:
        respuesta = self._pedir("GET", "/api/v1/sites/builds/latest")
        datos = respuesta.json()
        return Construccion(**datos) if datos else None
