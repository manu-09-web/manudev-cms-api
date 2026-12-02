from fastapi import APIRouter, Depends

from config.seguridad import email_de_la_sesion
from models.Usuario import Credenciales, Sesion, Usuario
from services.AuthService import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Sesión"])
servicio = AuthService()


@router.post("/login", response_model=Sesion, summary="Iniciar sesión en el panel (correo y contraseña)")
def iniciar_sesion(credenciales: Credenciales):
    return servicio.iniciar_sesion(credenciales)


@router.get("/me", response_model=Usuario, summary="¿Quién tiene la sesión abierta?")
def quien_soy(email: str = Depends(email_de_la_sesion)):
    return servicio.quien_soy(email)
