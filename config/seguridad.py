"""Quién puede usar la API. Header "Authorization: Bearer <token>", donde el token es:
- la sesión (JWT) que entrega POST /api/v1/auth/login al panel, o
- el token de servicio CMS_TOKEN, que usan las otras APIs (el Generador)."""
import hashlib
import secrets
from datetime import timedelta

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config.ajustes import CMS_TOKEN, HORAS_SESION, JWT_SECRET
from config.errores import ErrorAPI
from config.ids import ahora

# auto_error=False para responder el 401 con nuestro formato y no con el de FastAPI
esquema_bearer = HTTPBearer(auto_error=False, description="Sesión del panel o token de servicio")


def hash_contrasena(contrasena: str) -> str:
    # scrypt está hecho para contraseñas: es lento a propósito para que adivinarlas cueste mucho
    sal = secrets.token_hex(16)
    hash_ = hashlib.scrypt(contrasena.encode(), salt=bytes.fromhex(sal), n=2**14, r=8, p=1).hex()
    return f"scrypt${sal}${hash_}"


def contrasena_correcta(contrasena: str, guardado: str) -> bool:
    _, sal, hash_ = guardado.split("$")
    calculado = hashlib.scrypt(contrasena.encode(), salt=bytes.fromhex(sal), n=2**14, r=8, p=1).hex()
    return secrets.compare_digest(calculado, hash_)


def crear_sesion(email: str) -> tuple[str, str]:
    vence = ahora() + timedelta(hours=HORAS_SESION)
    token = jwt.encode({"sub": email, "exp": vence}, JWT_SECRET, algorithm="HS256")
    return token, vence.isoformat()


def token_valido(token: str | None) -> bool:
    if not token:
        return False
    # compare_digest tarda lo mismo acierte o no: no da pistas por el tiempo de respuesta
    if secrets.compare_digest(token.encode(), CMS_TOKEN.encode()):
        return True
    try:
        jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return True
    except jwt.PyJWTError:
        return False


def verificar_token(credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer)) -> None:
    if credenciales is None:
        raise ErrorAPI(401, "token_faltante", "Falta el header Authorization: Bearer <token>.")
    if not token_valido(credenciales.credentials):
        raise ErrorAPI(401, "token_invalido", "La sesión venció o el token no es válido. Vuelve a iniciar sesión.")


def email_de_la_sesion(credenciales: HTTPAuthorizationCredentials | None = Depends(esquema_bearer)) -> str:
    try:
        return jwt.decode(credenciales.credentials if credenciales else "", JWT_SECRET, algorithms=["HS256"])["sub"]
    except jwt.PyJWTError:
        raise ErrorAPI(401, "token_invalido", "La sesión venció o no es válida.")
