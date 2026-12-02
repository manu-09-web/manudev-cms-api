"""Conexión con PostgreSQL. La primera vez que se usa crea las tablas si no existen (db/esquema.sql).
Se abre "perezosa" (al primer uso) porque en Vercel cada función puede arrancar en frío."""
from contextlib import contextmanager
from pathlib import Path
from threading import Lock

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from config.ajustes import DATABASE_URL

ESQUEMA = Path(__file__).resolve().parent.parent / "db" / "esquema.sql"

_pool: ConnectionPool | None = None
_candado = Lock()


def abrir() -> ConnectionPool:
    global _pool
    with _candado:
        if _pool is None:
            if not DATABASE_URL:
                raise RuntimeError("Falta DATABASE_URL en el archivo .env (ver .env.example).")
            # Neon cierra las conexiones quietas: check revisa cada una antes de prestarla y cambia las muertas
            pool = ConnectionPool(DATABASE_URL, kwargs={"row_factory": dict_row}, min_size=1, max_size=5,
                                  max_idle=60, check=ConnectionPool.check_connection, open=True)
            with pool.connection() as con:
                con.execute(ESQUEMA.read_text(encoding="utf-8"))
            _pool = pool
    return _pool


def cerrar() -> None:
    if _pool is not None:
        _pool.close()


@contextmanager
def conexion():
    """Todo lo que se haga dentro del `with` es una sola transacción: si algo falla, se deshace completo."""
    with abrir().connection() as con:
        yield con


def responde() -> bool:
    try:
        with conexion() as con:
            con.execute("SELECT 1")
        return True
    except Exception:
        return False
