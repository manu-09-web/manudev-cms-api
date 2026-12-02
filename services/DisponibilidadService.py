from config.errores import ErrorAPI
from models.Disponibilidad import Disponibilidad
from repositories.DisponibilidadRepository import DisponibilidadRepository


class DisponibilidadService:

    def __init__(self, repositorio: DisponibilidadRepository | None = None):
        self.repositorio = repositorio or DisponibilidadRepository()

    def revisar(self) -> Disponibilidad:
        if not self.repositorio.base_de_datos_responde():
            raise ErrorAPI(503, "base_de_datos_no_disponible", "No se pudo conectar con PostgreSQL.")
        return Disponibilidad(estado="ok", base_de_datos="ok")
