"""Idempotency-Key: si la consola repite una petición con la misma clave, se devuelve la respuesta guardada
en lugar de crear o publicar dos veces."""
import hashlib
import json
from collections.abc import Callable

from config.errores import ErrorAPI
from repositories.IdempotenciaRepository import IdempotenciaRepository

Resultado = tuple[int, dict | None]


class IdempotenciaService:

    def __init__(self, repositorio: IdempotenciaRepository | None = None):
        self.repositorio = repositorio or IdempotenciaRepository()

    def ejecutar(self, clave: str | None, ruta: str, cuerpo: dict | None, horas: int,
                 accion: Callable[[], Resultado]) -> Resultado:
        """`accion` hace el trabajo real y devuelve (estado_http, respuesta)."""
        if clave is None:
            return accion()
        if not 8 <= len(clave) <= 255:
            raise ErrorAPI(422, "idempotency_key_invalida", "Idempotency-Key debe tener entre 8 y 255 caracteres.")

        huella = hashlib.sha256(json.dumps(cuerpo, sort_keys=True, default=str).encode()).hexdigest()
        guardada = self.repositorio.buscar(clave, ruta)
        if guardada:
            if guardada["huella_cuerpo"] != huella:
                raise ErrorAPI(422, "idempotency_key_en_uso",
                               "Esa Idempotency-Key ya se usó con otros datos; genera una clave nueva.")
            return guardada["estado_http"], guardada["respuesta"]

        estado, respuesta = accion()
        # Solo se guardan los éxitos: si hubo error, la consola puede corregir y reintentar con la misma clave
        self.repositorio.guardar(clave, ruta, huella, estado, respuesta, horas)
        return estado, respuesta
