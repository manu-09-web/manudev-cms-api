"""Sube imágenes a Vercel Blob (almacenamiento de archivos de Vercel) con su API HTTP."""
import httpx

from config.ajustes import BLOB_READ_WRITE_TOKEN
from config.errores import ErrorAPI
from models.Imagen import Imagen


class ImagenRepository:

    def configurado(self) -> bool:
        return bool(BLOB_READ_WRITE_TOKEN)

    def subir(self, nombre: str, contenido: bytes, tipo: str) -> Imagen:
        try:
            respuesta = httpx.put(
                f"https://blob.vercel-storage.com/blog/{nombre}",
                content=contenido,
                headers={
                    "authorization": f"Bearer {BLOB_READ_WRITE_TOKEN}",
                    "x-api-version": "7",
                    "x-content-type": tipo,
                    # Agrega letras al final del nombre para que dos imágenes "foto.png" no se pisen
                    "x-add-random-suffix": "1",
                },
                timeout=30,
            )
        except httpx.HTTPError:
            raise ErrorAPI(503, "blob_no_disponible", "No se pudo conectar con Vercel Blob.")
        if respuesta.status_code >= 400:
            raise ErrorAPI(502, "blob_error", f"Vercel Blob respondió {respuesta.status_code}: {respuesta.text[:200]}")
        datos = respuesta.json()
        return Imagen(url=datos["url"], pathname=datos["pathname"], size=len(contenido))
