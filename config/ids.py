import os
import time
import uuid
from datetime import datetime, timezone


def nuevo_id() -> str:
    """UUIDv7: los primeros 48 bits son la hora en milisegundos, así los ids salen ordenados por fecha.
    Se arma a mano porque uuid.uuid7() solo existe desde Python 3.14 y Vercel usa 3.13."""
    milisegundos = time.time_ns() // 1_000_000
    azar = int.from_bytes(os.urandom(10), "big")
    valor = (milisegundos << 80) | azar
    valor = (valor & ~(0xF << 76)) | (0x7 << 76)    # versión 7
    valor = (valor & ~(0x3 << 62)) | (0x2 << 62)    # variante RFC 4122
    return str(uuid.UUID(int=valor))


def es_uuid(valor: str) -> bool:
    try:
        uuid.UUID(valor)
        return True
    except ValueError:
        return False


def ahora() -> datetime:
    return datetime.now(timezone.utc)
