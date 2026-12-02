"""Variables de entorno. Se leen del sistema o, si no están, del archivo .env de esta carpeta."""
import os
from pathlib import Path


def _cargar_env() -> None:
    ruta = Path(__file__).resolve().parent.parent / ".env"
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            os.environ.setdefault(clave.strip(), valor.strip())


_cargar_env()

DATABASE_URL = os.getenv("DATABASE_URL", "")
# Token de servicio: lo usan las otras APIs (el Generador) para leer el CMS
CMS_TOKEN = os.getenv("CMS_TOKEN", "dev-cms-token")

# Tu cuenta del panel. El usuario se crea solo la primera vez que inicias sesión
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@manu.dev")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "cambia-esta-contrasena")
ADMIN_NAME = os.getenv("ADMIN_NAME", "Manuel Herrera")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-jwt-secret-cambialo-en-produccion")
HORAS_SESION = int(os.getenv("HORAS_SESION", "12"))

# Vercel Blob (imágenes). Se obtiene en Vercel > Storage > Blob > .env.local
BLOB_READ_WRITE_TOKEN = os.getenv("BLOB_READ_WRITE_TOKEN", "")

# Dirección con la que el agente revisor puede llamar de regreso a este CMS
CMS_URL_PUBLICA = os.getenv("CMS_URL_PUBLICA", "http://localhost:8080")

GENERADOR_URL = os.getenv("GENERADOR_URL", "http://127.0.0.1:8001")
GENERADOR_TOKEN = os.getenv("GENERADOR_TOKEN", "dev-generador-token")
# 60 s: en el plan gratis de Render el Generador se duerme y tarda en despertar
TIEMPO_GENERADOR = int(os.getenv("TIEMPO_GENERADOR", "60"))
METRICAS_URL = os.getenv("METRICAS_URL", "http://127.0.0.1:8002")
METRICAS_SITIO = os.getenv("METRICAS_SITIO", "blog-manudev")
# Vacío = se usa el revisor local (revisiones básicas dentro del CMS)
REVISOR_URL = os.getenv("REVISOR_URL", "")

# Orígenes que pueden llamar a la API desde el navegador (la consola de administración)
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
