"""CMS de manu.dev: plantillas y documentos por bloques, revisión, publicación al generador y métricas."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.ajustes import CORS_ORIGINS
from config.errores import registrar_manejadores_de_errores
from controllers import (AuthController, BlogController, DisponibilidadController, DocumentoController,
                         ImagenController, MetricasController, PlantillaController, PublicacionController,
                         RevisionController, VistaPreviaController)

app = FastAPI(title="CMS Core API · manu.dev", version="2.0.0",
              description="Plantillas y documentos por bloques: borrador → revisión → publicado → archivado. "
                          "Publica el blog con el Generador y consulta las visitas a Métricas.")

app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"],
                   allow_headers=["Authorization", "Content-Type", "Idempotency-Key"])
registrar_manejadores_de_errores(app)

app.include_router(DisponibilidadController.router)
app.include_router(AuthController.router)
app.include_router(PlantillaController.router)
# VistaPrevia antes que Documento: así POST /documents/preview no se confunde con otra ruta
app.include_router(VistaPreviaController.router)
app.include_router(DocumentoController.router)
app.include_router(RevisionController.router)
app.include_router(PublicacionController.router)
app.include_router(MetricasController.router)
app.include_router(BlogController.router)
app.include_router(ImagenController.router)
