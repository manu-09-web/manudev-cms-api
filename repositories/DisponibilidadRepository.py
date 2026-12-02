from config import basedatos


class DisponibilidadRepository:

    def base_de_datos_responde(self) -> bool:
        return basedatos.responde()
