from fastapi import APIRouter, Depends, Header, Response

from config.respuestas import responder
from config.seguridad import verificar_token
from models.Plantilla import (ListaDePlantillas, PeticionCss, PlantillaActualizada, PlantillaCambios,
                              PlantillaCreada, PlantillaEliminada, PlantillaNueva, Preset, TipoDestino)
from services import TemaService
from services.IdempotenciaService import IdempotenciaService
from services.PlantillaService import PlantillaService

router = APIRouter(prefix="/api/v1/templates", tags=["Plantillas"], dependencies=[Depends(verificar_token)])
servicio = PlantillaService()
idempotencia = IdempotenciaService()


@router.get("/presets", response_model=list[Preset], summary="Plantillas de ejemplo para crear con un clic")
def plantillas_de_ejemplo():
    return TemaService.PRESETS


@router.get("/options", summary="Opciones válidas de layout_structure (para el editor de plantillas)")
def opciones_del_tema():
    return {"base": TemaService.TEMA_BASE, "opciones": TemaService.OPCIONES, "rangos": TemaService.RANGOS,
            "code_theme": TemaService.TEMAS_DE_CODIGO}


@router.post("/css", summary="CSS del blog para un layout_structure (vista previa del editor de plantillas)")
def css_de_plantilla(peticion: PeticionCss):
    return Response(TemaService.css(peticion.layout_structure), media_type="text/css")


@router.post("", response_model=PlantillaCreada, status_code=201, summary="1. Crear plantilla")
def crear_plantilla(datos: PlantillaNueva, idempotency_key: str | None = Header(None)):
    def accion():
        plantilla = servicio.crear(datos)
        return 201, PlantillaCreada(**plantilla.model_dump()).model_dump(mode="json")
    return responder(*idempotencia.ejecutar(idempotency_key, "POST /templates", datos.model_dump(mode="json"), 24, accion))


@router.get("", response_model=ListaDePlantillas, summary="2. Listar plantillas (paginación por cursor)")
def listar_plantillas(target_type: TipoDestino | None = None, cursor: str | None = None, limit: int = 20):
    return servicio.listar(target_type.value if target_type else None, cursor, limit)


@router.put("/{template_id}", response_model=PlantillaActualizada, summary="3. Actualizar plantilla")
def actualizar_plantilla(template_id: str, cambios: PlantillaCambios):
    return servicio.actualizar(template_id, cambios).model_dump()


@router.delete("/{template_id}", response_model=PlantillaEliminada,
               summary="4. Eliminar plantilla y reasignar sus borradores")
def eliminar_plantilla(template_id: str, fallback_template_id: str | None = None):
    reasignados, respaldo = servicio.eliminar(template_id, fallback_template_id)
    return PlantillaEliminada(deleted_template_id=template_id, reassigned_drafts_count=reasignados,
                              active_fallback_template_id=respaldo)
