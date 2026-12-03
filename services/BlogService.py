from config.errores import ErrorAPI
from models.Blog import AjustesBlog
from models.Construccion import Construccion
from repositories.BlogRepository import BlogRepository
from repositories.GeneradorRepository import GeneradorRepository
from services.PlantillaService import PlantillaService


class BlogService:

    def __init__(self, repositorio: BlogRepository | None = None, plantillas: PlantillaService | None = None,
                 generador: GeneradorRepository | None = None):
        self.repositorio = repositorio or BlogRepository()
        self.plantillas = plantillas or PlantillaService()
        self.generador = generador or GeneradorRepository()

    def ajustes(self) -> AjustesBlog:
        return self.repositorio.obtener()

    def guardar_ajustes(self, ajustes: AjustesBlog) -> AjustesBlog:
        if ajustes.theme_template_id is not None:
            plantilla = self.plantillas.buscar(ajustes.theme_template_id)
            if plantilla is None:
                raise ErrorAPI(422, "plantilla_no_encontrada", "La plantilla elegida como tema no existe.")
        for campo in ("github_url", "linkedin_url", "portfolio_url"):
            valor = getattr(ajustes, campo)
            if valor and not valor.startswith("https://"):
                raise ErrorAPI(422, "url_invalida", f"{campo} debe empezar con https://")
        self.repositorio.guardar(ajustes)
        return ajustes

    def tema(self) -> dict:
        """El layout_structure de la plantilla elegida como tema (colores, tipografía...)."""
        tema_id = self.repositorio.obtener().theme_template_id
        plantilla = self.plantillas.buscar(tema_id) if tema_id else None
        return plantilla.layout_structure if plantilla else {}

    def publicar_blog(self) -> Construccion:
        return self.generador.construir_blog()

    def ultima_construccion(self) -> Construccion | None:
        return self.generador.ultima_construccion()
