from config.basedatos import conexion
from config.ids import ahora


class UsuarioRepository:

    def obtener(self, email: str) -> dict | None:
        with conexion() as con:
            return con.execute("SELECT email, nombre, hash_contrasena FROM usuarios WHERE email = %s",
                               (email,)).fetchone()

    def contar(self) -> int:
        with conexion() as con:
            return con.execute("SELECT count(*) AS total FROM usuarios").fetchone()["total"]

    def crear(self, email: str, nombre: str, hash_contrasena: str) -> None:
        with conexion() as con:
            con.execute("INSERT INTO usuarios (email, nombre, hash_contrasena, creado_en) VALUES (%s, %s, %s, %s) "
                        "ON CONFLICT (email) DO NOTHING", (email, nombre, hash_contrasena, ahora()))
