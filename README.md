# manu.dev · CMS Core API

CMS hecho desde cero: **plantillas** y **documentos por bloques** que pasan por
borrador → revisión → publicado → archivado. Al publicar manda el documento al
**Generador**, y las visitas las consulta a **Métricas**. Guarda todo en **PostgreSQL**.

| Puerto | Token de desarrollo | Base de datos |
|---|---|---|
| 8080 | `dev-cms-token` (variable `CMS_TOKEN`) | PostgreSQL (variable `DATABASE_URL`) |

```
manudev-cms-core/
├── main.py                         ← arma la app, conecta la BD y los controllers
├── controllers/                    ← reciben la petición HTTP y responden
│   ├── PlantillaController.py      ← rutas 1–4
│   ├── DocumentoController.py      ← rutas 5, 6, 7, 13 (+ listar)
│   ├── RevisionController.py       ← rutas 9 y 10
│   ├── PublicacionController.py    ← rutas 11 y 12
│   ├── MetricasController.py       ← ruta 14
│   ├── VistaPreviaController.py    ← ruta 8 (WebSocket)
│   └── DisponibilidadController.py
├── services/                       ← reglas e invariantes de la especificación
│   ├── PlantillaService.py
│   ├── DocumentoService.py
│   ├── RevisionService.py          ← incluye el revisor local
│   ├── PublicacionService.py
│   ├── MetricasService.py
│   ├── VistaPreviaService.py       ← bloques → HTML
│   └── IdempotenciaService.py      ← Idempotency-Key
├── repositories/                   ← acceso a los datos
│   ├── PlantillaRepository.py      ← PostgreSQL
│   ├── DocumentoRepository.py      ← PostgreSQL
│   ├── IdempotenciaRepository.py   ← PostgreSQL
│   ├── GeneradorRepository.py      ← API del Generador
│   ├── MetricasRepository.py       ← API de Métricas
│   └── RevisorRepository.py        ← agente revisor externo (opcional)
├── models/                         ← cómo son los datos
│   ├── Plantilla.py
│   ├── Documento.py
│   └── Metricas.py
├── config/                         ← lo que usan varias capas
│   ├── ajustes.py                  ← variables del .env
│   ├── basedatos.py                ← conexión a PostgreSQL
│   ├── errores.py                  ← formato {"error": {"codigo", "mensaje"}}
│   ├── seguridad.py                ← token Bearer
│   └── ids.py                      ← UUIDv7 y fecha actual
├── db/esquema.sql                  ← tablas (se crean solas al arrancar)
└── pruebas/  +  pruebas-curl.txt
```

## Instalar (una sola vez)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Luego abre `.env` y pon tu `DATABASE_URL` (la "connection string" de Neon). **El `.env` no se sube a GitHub.**

## Correr

```powershell
python -m uvicorn main:app --port 8080 --reload
```

Documentación interactiva: http://localhost:8080/docs · Pruebas: `pruebas-curl.txt`.

## Rutas

| # | Método y ruta | Qué hace |
|---|---|---|
| 1 | `POST /api/v1/templates` | Crear plantilla |
| 2 | `GET /api/v1/templates` | Listar (`?target_type`, `?cursor`, `?limit`) |
| 3 | `PUT /api/v1/templates/{id}` | Actualizar |
| 4 | `DELETE /api/v1/templates/{id}` | Borrar y reasignar sus borradores (`?fallback_template_id`) |
| 5 | `POST /api/v1/documents` | Crear documento en BORRADOR |
| — | `GET /api/v1/documents` | Listar (extra para la consola: `?status`, `?content_type`) |
| 6 | `GET /api/v1/documents/{id}` | Ver un documento |
| 7 | `PUT /api/v1/documents/{id}` | Editar bloques y metadatos |
| 8 | `WS /api/v1/documents/{id}/live-preview?token=` | Vista previa en vivo |
| 9 | `POST /api/v1/documents/{id}/submit-review` | Mandar a revisión |
| 10 | `POST /api/v1/documents/{id}/review-report` | Dictamen del agente (callback) |
| 11 | `POST /api/v1/documents/{id}/publish` | Publicar y mandar al Generador |
| 12 | `POST /api/v1/documents/{id}/archive` | Archivar |
| 13 | `DELETE /api/v1/documents/{id}` | Borrar un borrador |
| 14 | `GET /api/v1/documents/{id}/metrics` | Métricas (pasamanos a Métricas) |

### Rutas extra (panel y blog)

| Método y ruta | Qué hace |
|---|---|
| `POST /api/v1/auth/login` | Correo y contraseña → sesión (JWT, dura `HORAS_SESION`) |
| `GET /api/v1/auth/me` | Quién tiene la sesión |
| `POST /api/v1/documents/preview` | Vista previa por HTTP (la usa el panel; Vercel no mantiene WebSockets) |
| `GET /api/v1/documents?q=&tag=` | Buscador por título/slug y por etiqueta (`metadata_values.tags`) |
| `GET` / `PUT /api/v1/blog` | Ajustes del blog: título, autor, redes y tema (`theme_template_id`) |
| `GET /api/v1/blog/theme` | `layout_structure` de la plantilla elegida como tema (lo lee el Generador) |
| `POST /api/v1/blog/builds` | Publicar el blog: el Generador lo arma y lo sube a Vercel |
| `GET /api/v1/blog/builds/latest` | Estado de la última publicación |
| `GET /api/v1/blog/metrics?days=` | Visitas del blog: por día, por entrada y de dónde llegan |
| `POST /api/v1/uploads` | Subir imagen a Vercel Blob (máx. 4 MB) |

Quién puede entrar: el panel usa la **sesión** del login; el Generador usa el **token de servicio** `CMS_TOKEN`.

## Decisiones que no venían en la especificación

- **Idempotency-Key** es opcional: si llega, una petición repetida devuelve la misma respuesta; si llega con otros datos, 422.
- **Revisor:** si `REVISOR_URL` está vacío, el CMS hace una revisión básica (bloques vacíos, espacios dobles,
  palabras repetidas, imágenes sin `alt`, código sin lenguaje, sin encabezados) y responde 200. Con agente
  externo responde 202 y el dictamen llega por la ruta 10.
- **Vista previa:** no hay servidor de previsualización aparte, así que el CMS convierte los bloques a HTML.
  Los cambios no se guardan. Errores del WebSocket: cierre 4401 (token), 4404 (no existe), 4409 (no editable).
- **Publicar:** el documento pasa a PUBLICADO y se le pide al Generador reconstruir el blog completo (202).
  Si el Generador no responde, el documento sí queda publicado (`blog_rebuild_requested: false`) y el blog
  se reconstruye después desde el panel. Archivar también reconstruye el blog para quitar la entrada.
- **Métricas:** los campos que Métricas no mide (rebote, conversión, anuncios…) llegan en `null`, no se inventan.
- Un documento publicado no puede cambiar su `slug` ni su plantilla.
