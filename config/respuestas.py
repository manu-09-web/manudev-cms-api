from fastapi.responses import JSONResponse, Response


def responder(estado: int, contenido: dict | None) -> Response:
    """Convierte (estado_http, cuerpo) en la respuesta HTTP. Sin cuerpo = respuesta vacía."""
    if contenido is None:
        return Response(status_code=estado)
    return JSONResponse(status_code=estado, content=contenido)
