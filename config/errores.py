"""Formato único de errores: {"error": {"codigo": "...", "mensaje": "..."}}"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErrorAPI(Exception):

    def __init__(self, estado_http: int, codigo: str, mensaje: str):
        self.estado_http = estado_http
        self.codigo = codigo
        self.mensaje = mensaje


def respuesta_error(estado_http: int, codigo: str, mensaje: str, headers: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=estado_http,
        content={"error": {"codigo": codigo, "mensaje": mensaje}},
        headers=headers,
    )


def registrar_manejadores_de_errores(app: FastAPI) -> None:

    @app.exception_handler(ErrorAPI)
    async def manejar_error_api(request: Request, exc: ErrorAPI):
        # El estándar HTTP pide indicar en un 401 qué autenticación se espera
        headers = {"WWW-Authenticate": "Bearer"} if exc.estado_http == 401 else None
        return respuesta_error(exc.estado_http, exc.codigo, exc.mensaje, headers)

    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(request: Request, exc: RequestValidationError):
        detalles = []
        for error in exc.errors():
            campo = ".".join(str(parte) for parte in error["loc"] if parte not in ("query", "path"))
            detalles.append(f"{campo}: {error['msg']}")
        return respuesta_error(422, "parametro_invalido", "; ".join(detalles))

    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(request: Request, exc: StarletteHTTPException):
        codigos = {404: "ruta_no_encontrada", 405: "metodo_no_permitido"}
        return respuesta_error(exc.status_code, codigos.get(exc.status_code, "error_http"), str(exc.detail))
