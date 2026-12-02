import re

from config.errores import ErrorAPI
from models.Imagen import Imagen
from repositories.ImagenRepository import ImagenRepository

TIPOS_PERMITIDOS = {"image/png", "image/jpeg", "image/webp", "image/gif", "image/svg+xml"}
# Vercel no acepta peticiones de más de 4.5 MB; se deja margen
MAXIMO_BYTES = 4 * 1024 * 1024


class ImagenService:

    def __init__(self, repositorio: ImagenRepository | None = None):
        self.repositorio = repositorio or ImagenRepository()

    def subir(self, nombre: str, contenido: bytes, tipo: str) -> Imagen:
        if not self.repositorio.configurado():
            raise ErrorAPI(503, "imagenes_no_configuradas",
                           "Falta BLOB_READ_WRITE_TOKEN: conecta Vercel Blob al proyecto del CMS.")
        if tipo not in TIPOS_PERMITIDOS:
            raise ErrorAPI(415, "tipo_no_permitido", "Solo se aceptan imágenes PNG, JPG, WEBP, GIF o SVG.")
        if len(contenido) > MAXIMO_BYTES:
            raise ErrorAPI(413, "imagen_muy_pesada", "La imagen pesa más de 4 MB; redúcela antes de subirla.")
        # Nombre limpio para la URL: solo letras, números, guiones y punto
        limpio = re.sub(r"[^a-z0-9.\-]+", "-", nombre.lower()).strip("-") or "imagen"
        return self.repositorio.subir(limpio, contenido, tipo)
