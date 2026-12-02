from datetime import timedelta

from psycopg.types.json import Jsonb

from config.basedatos import conexion
from config.ids import ahora


class IdempotenciaRepository:

    def buscar(self, clave: str, ruta: str) -> dict | None:
        with conexion() as con:
            con.execute("DELETE FROM claves_idempotencia WHERE expira_en < %s", (ahora(),))
            return con.execute(
                "SELECT huella_cuerpo, estado_http, respuesta FROM claves_idempotencia "
                "WHERE clave = %s AND ruta = %s", (clave, ruta)).fetchone()

    def guardar(self, clave: str, ruta: str, huella_cuerpo: str, estado_http: int,
                respuesta: dict | None, horas: int) -> None:
        with conexion() as con:
            con.execute(
                "INSERT INTO claves_idempotencia (clave, ruta, huella_cuerpo, estado_http, respuesta, expira_en) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (clave, ruta) DO NOTHING",
                (clave, ruta, huella_cuerpo, estado_http, Jsonb(respuesta), ahora() + timedelta(hours=horas)))
