"""El blog público: sus ajustes, su tema, publicarlo con el Generador y sus métricas generales."""
from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse

from config.seguridad import verificar_token
from models.Blog import AjustesBlog
from models.Construccion import Construccion
from services import TemaService
from services.BlogService import BlogService
from services.MetricasService import MetricasService

router = APIRouter(prefix="/api/v1/blog", tags=["Blog"], dependencies=[Depends(verificar_token)])
servicio = BlogService()
metricas = MetricasService()


@router.get("", response_model=AjustesBlog, summary="Ajustes del blog (título, tema, redes)")
def ver_ajustes():
    return servicio.ajustes()


@router.put("", response_model=AjustesBlog, summary="Guardar ajustes del blog (incluye elegir el tema)")
def guardar_ajustes(ajustes: AjustesBlog):
    return servicio.guardar_ajustes(ajustes)


@router.get("/theme", summary="Tema del blog: layout_structure de la plantilla elegida, ya completo")
def ver_tema():
    return TemaService.normalizar(servicio.tema())


@router.get("/theme.css", summary="CSS del blog con el tema elegido (lo usa el Generador)")
def css_del_tema():
    return Response(TemaService.css(servicio.tema()), media_type="text/css")


@router.post("/builds", response_model=Construccion, status_code=202, summary="Publicar el blog (armarlo y subirlo)")
def publicar_blog():
    return JSONResponse(status_code=202, content=servicio.publicar_blog().model_dump(mode="json"))


@router.get("/builds/latest", response_model=Construccion | None, summary="Estado de la última publicación")
def ultima_construccion():
    return servicio.ultima_construccion()


@router.get("/metrics", summary="Visitas del blog completo: por día, por página y de dónde llegan")
def metricas_del_blog(days: int = 30):
    return metricas.resumen_del_blog(days)
