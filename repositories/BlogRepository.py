from psycopg.types.json import Jsonb

from config.basedatos import conexion
from models.Blog import AjustesBlog


class BlogRepository:

    def obtener(self) -> AjustesBlog:
        with conexion() as con:
            fila = con.execute("SELECT datos FROM ajustes_blog WHERE id = 1").fetchone()
        return AjustesBlog(**fila["datos"]) if fila else AjustesBlog()

    def guardar(self, ajustes: AjustesBlog) -> None:
        with conexion() as con:
            con.execute("INSERT INTO ajustes_blog (id, datos) VALUES (1, %s) "
                        "ON CONFLICT (id) DO UPDATE SET datos = EXCLUDED.datos", (Jsonb(ajustes.model_dump()),))
