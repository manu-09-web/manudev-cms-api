from pydantic import BaseModel


class Disponibilidad(BaseModel):
    estado: str
    base_de_datos: str
