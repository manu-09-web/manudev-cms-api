from fastapi import APIRouter, Depends, File, UploadFile

from config.seguridad import verificar_token
from models.Imagen import Imagen
from services.ImagenService import ImagenService

router = APIRouter(prefix="/api/v1/uploads", tags=["Imágenes"], dependencies=[Depends(verificar_token)])
servicio = ImagenService()


@router.post("", response_model=Imagen, status_code=201, summary="Subir una imagen (Vercel Blob, máx. 4 MB)")
def subir_imagen(archivo: UploadFile = File(...)):
    return servicio.subir(archivo.filename or "imagen", archivo.file.read(), archivo.content_type or "")
