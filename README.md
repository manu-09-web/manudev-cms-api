# manu.dev · CMS Core API

CMS hecho desde cero: **plantillas** y **documentos por bloques** que pasan por
borrador → revisión → publicado → archivado. Al publicar manda el documento al
**Generador**, y las visitas las consulta a **Métricas**. Guarda todo en **PostgreSQL**.

| Puerto | Token de desarrollo | Base de datos |
|---|---|---|
| 8080 | `dev-cms-token` (variable `CMS_TOKEN`) | PostgreSQL (variable `DATABASE_URL`) |

Cada petición recorre las capas en orden: **controller → service → repository**, y todas comparten los **models**.

| Capa | Qué hace | Qué NO hace |
|---|---|---|
| `controllers/` | Recibe la petición HTTP, llama al service y arma la respuesta | Reglas, SQL |
| `services/` | Valida y aplica las reglas e invariantes de la especificación | HTTP, SQL |
| `repositories/` | Lee y escribe en la fuente de datos (PostgreSQL u otra API) | Reglas |
| `models/` | Cómo son los datos, un archivo por entidad | Lógica |
| `config/` | Lo común: conexión, errores, sesión, variables de entorno | — |

```
manudev-cms-core/
├── main.py                       ← arma la app y conecta los controllers
├── controllers/   services/   repositories/   models/
│   Plantilla      Plantilla   Plantilla       Plantilla
│   Documento      Documento   Documento       Documento
│   Revision       Revision    Revisor         Revision
│   Publicacion    Publicacion Generador       Construccion
│   Blog           Blog, Tema  Blog            Blog
│   Metricas       Metricas    Metricas        Metricas
│   Imagen         Imagen      Imagen          Imagen
│   VistaPrevia    VistaPrevia —               VistaPrevia
│   Auth           Auth        Usuario         Usuario
│   Disponibilidad Disponib.   Disponibilidad  Disponibilidad
│   —              Idempotencia Idempotencia   —
├── config/        ajustes, basedatos, errores, respuestas, seguridad, ids
├── db/esquema.sql ← tablas (se crean solas al arrancar)
└── pruebas/  +  pruebas-curl.txt
```

## Instalar (una sola vez)

📄 **Documentación de la API:** [PDF](docs/Especificacion_API_CMS_v2.pdf) · [Markdown](docs/Especificacion_API_CMS_v2.md)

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
