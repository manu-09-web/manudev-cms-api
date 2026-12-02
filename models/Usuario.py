from pydantic import BaseModel, Field


class Credenciales(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    password: str = Field(min_length=1, max_length=200)


class Usuario(BaseModel):
    email: str
    nombre: str


class Sesion(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: str
    usuario: Usuario
