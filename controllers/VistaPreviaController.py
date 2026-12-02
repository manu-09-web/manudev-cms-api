"""8. Vista previa en vivo (pantalla dividida: editor a la izquierda, resultado a la derecha).
Hay dos formas: WebSocket (la de la especificación, para correr en tu compu) y una petición HTTP normal,
que es la que usa el panel porque Vercel no mantiene conexiones WebSocket abiertas."""
import asyncio

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from config.errores import ErrorAPI
from config.ids import ahora, nuevo_id
from config.seguridad import token_valido, verificar_token
from models.Documento import BloqueEntrada
from services.DocumentoService import DocumentoService, preparar_bloques
from services.VistaPreviaService import aplicar_cambios, renderizar, renderizar_bloques, se_puede_editar

router = APIRouter(prefix="/api/v1/documents", tags=["Vista previa"])
documentos = DocumentoService()


class PeticionVistaPrevia(BaseModel):
    title: str = Field(default="", max_length=200)
    canvas_blocks: list[BloqueEntrada] = Field(default_factory=list)


class VistaPrevia(BaseModel):
    rendered_preview_payload: str
    sync_timestamp: str


@router.post("/preview", response_model=VistaPrevia, dependencies=[Depends(verificar_token)],
             summary="8b. Vista previa por HTTP: manda los bloques y regresa el HTML (no guarda nada)")
def vista_previa_http(peticion: PeticionVistaPrevia):
    # Mientras escribes el orden puede tener huecos: se renumera antes de validar
    bloques = [b.model_copy(update={"order_index": i}) for i, b in enumerate(peticion.canvas_blocks, start=1)]
    html = renderizar_bloques(peticion.title, preparar_bloques(bloques))
    return VistaPrevia(rendered_preview_payload=html, sync_timestamp=ahora().isoformat())

LATIDO_SEGUNDOS = 30


@router.websocket("/{document_id}/live-preview")
async def vista_previa(ws: WebSocket, document_id: str, token: str | None = None):
    await ws.accept()
    if not token_valido(token):
        await ws.close(code=4401, reason="token_invalido")
        return
    try:
        doc = await run_in_threadpool(documentos.obtener, document_id)
    except ErrorAPI as e:
        await ws.close(code=4404, reason=e.codigo)
        return
    if not se_puede_editar(doc):
        # Equivale al 409 de la especificación
        await ws.close(code=4409, reason="documento_no_editable")
        return

    session_id = nuevo_id()

    async def enviar_vista() -> None:
        await ws.send_json({"session_id": session_id, "rendered_preview_payload": renderizar(doc),
                            "sync_timestamp": ahora().isoformat()})

    await enviar_vista()
    try:
        while True:
            try:
                mensaje = await asyncio.wait_for(ws.receive_json(), timeout=LATIDO_SEGUNDOS)
            except asyncio.TimeoutError:
                await ws.send_json({"type": "heartbeat", "sync_timestamp": ahora().isoformat()})
                continue
            if mensaje.get("type") == "heartbeat":
                continue
            if mensaje.get("session_id") != session_id:
                await ws.send_json({"error": {"codigo": "sesion_invalida", "mensaje": "session_id no coincide."}})
                continue
            try:
                doc = aplicar_cambios(doc, mensaje.get("delta_canvas_blocks", []), mensaje.get("delta_metadata_values"))
            except ErrorAPI as e:
                await ws.send_json({"error": {"codigo": e.codigo, "mensaje": e.mensaje}})
                continue
            await enviar_vista()
    except WebSocketDisconnect:
        pass
