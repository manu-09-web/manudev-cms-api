from config.errores import ErrorAPI
from config.ids import ahora, es_uuid, nuevo_id
from models.Plantilla import ListaDePlantillas, Plantilla, PlantillaCambios, PlantillaNueva
from repositories.PlantillaRepository import PlantillaRepository

LIMITE_MAXIMO = 100


def validar_paginacion(cursor: str | None, limite: int) -> None:
    if not 1 <= limite <= LIMITE_MAXIMO:
        raise ErrorAPI(422, "parametro_invalido", f"limit debe estar entre 1 y {LIMITE_MAXIMO}.")
    if cursor is not None and not es_uuid(cursor):
        raise ErrorAPI(422, "cursor_invalido", "El cursor no es válido; usa el next_cursor de la respuesta anterior.")


class PlantillaService:

    def __init__(self, repositorio: PlantillaRepository | None = None):
        self.repositorio = repositorio or PlantillaRepository()

    def buscar(self, template_id: str) -> Plantilla | None:
        """Como obtener, pero regresa None en lugar de error si no existe."""
        return self.repositorio.obtener(template_id) if es_uuid(template_id) else None

    def obtener(self, template_id: str) -> Plantilla:
        plantilla = self.repositorio.obtener(template_id) if es_uuid(template_id) else None
        if plantilla is None:
            raise ErrorAPI(404, "plantilla_no_encontrada", f"No existe la plantilla '{template_id}'.")
        return plantilla

    def crear(self, datos: PlantillaNueva) -> Plantilla:
        if self.repositorio.obtener_por_nombre(datos.name):
            raise ErrorAPI(409, "nombre_duplicado", f"Ya existe una plantilla llamada '{datos.name}'.")
        # Invariante: siempre hay exactamente una por defecto, así que la primera lo es sí o sí
        es_la_primera = self.repositorio.contar() == 0
        plantilla = Plantilla(**datos.model_dump(), template_id=nuevo_id(), created_at=ahora())
        if es_la_primera:
            plantilla.is_default = True
        self.repositorio.crear(plantilla)
        return plantilla

    def listar(self, target_type: str | None, cursor: str | None, limite: int) -> ListaDePlantillas:
        validar_paginacion(cursor, limite)
        # Se pide uno de más para saber si hay otra página sin hacer un count
        plantillas = self.repositorio.listar(target_type, cursor, limite + 1)
        hay_mas = len(plantillas) > limite
        plantillas = plantillas[:limite]
        return ListaDePlantillas(items=plantillas, next_cursor=plantillas[-1].template_id if hay_mas else None)

    def actualizar(self, template_id: str, cambios: PlantillaCambios) -> Plantilla:
        actual = self.obtener(template_id)
        if cambios.target_type is not None and cambios.target_type != actual.target_type:
            raise ErrorAPI(409, "atributo_inmutable", "target_type no se puede cambiar después de crear la plantilla.")
        if cambios.allow_published_edit is not None and cambios.allow_published_edit != actual.allow_published_edit:
            raise ErrorAPI(409, "atributo_inmutable",
                           "allow_published_edit no se puede cambiar después de crear la plantilla.")
        if actual.is_default and not cambios.is_default:
            raise ErrorAPI(422, "plantilla_por_defecto_requerida",
                           "Es la plantilla por defecto: marca otra como is_default antes de quitársela a esta.")
        otra = self.repositorio.obtener_por_nombre(cambios.name)
        if otra and otra.template_id != template_id:
            raise ErrorAPI(409, "nombre_duplicado", f"Ya existe una plantilla llamada '{cambios.name}'.")

        nueva = Plantilla(**{**actual.model_dump(), **cambios.model_dump(
            include={"name", "description", "is_default", "metadata_contract", "layout_structure"})})
        self.repositorio.actualizar(nueva)
        return nueva

    def eliminar(self, template_id: str, fallback_id: str | None) -> tuple[int, str]:
        actual = self.obtener(template_id)
        if self.repositorio.contar() == 1:
            raise ErrorAPI(409, "ultima_plantilla", "Es la única plantilla: debe existir al menos una.")

        if fallback_id is not None:
            destino = self.repositorio.obtener(fallback_id) if es_uuid(fallback_id) else None
            if destino is None or destino.template_id == template_id:
                raise ErrorAPI(422, "fallback_invalido", f"La plantilla de respaldo '{fallback_id}' no existe.")
            if destino.target_type != actual.target_type:
                raise ErrorAPI(422, "fallback_incompatible",
                               "La plantilla de respaldo debe ser del mismo target_type que la que se borra.")
        else:
            # Sin respaldo: la más reciente del mismo tipo; si no hay, la más reciente de cualquiera
            destino = (self.repositorio.la_mas_reciente(template_id, actual.target_type.value)
                       or self.repositorio.la_mas_reciente(template_id))

        reasignados = self.repositorio.eliminar_y_reasignar(template_id, destino.template_id, actual.is_default)
        return reasignados, destino.template_id
