"""Peticiones al agente experto de revisión (servicio externo)."""
import httpx

from config.ajustes import REVISOR_URL
from config.errores import ErrorAPI

TIEMPO_LIMITE = 10


class RevisorRepository:

    def hay_agente(self) -> bool:
        return bool(REVISOR_URL)

    def solicitar(self, documento: dict, url_de_regreso: str) -> None:
        """El agente contesta después, llamando a url_de_regreso con su dictamen."""
        try:
            respuesta = httpx.post(f"{REVISOR_URL}/api/v1/reviews",
                                   json={"document": documento, "callback_url": url_de_regreso},
                                   timeout=TIEMPO_LIMITE)
        except httpx.TimeoutException:
            # Arranque en frío: la petición pudo llegar; el dictamen llegará por el callback
            return
        except httpx.HTTPError:
            raise ErrorAPI(503, "revisor_no_disponible", f"No se pudo conectar con el agente revisor ({REVISOR_URL}).")
        if respuesta.status_code >= 400:
            raise ErrorAPI(502, "revisor_error", f"El agente revisor respondió {respuesta.status_code}.")
