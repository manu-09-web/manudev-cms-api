# Especificación de Arquitectura y Contrato de Interfaz: API de Gestión de Contenido de manu.dev (`manudev-cms-api`)

**Autor:** Manuel Herrera · **Versión:** 2.0 · **Base de las rutas:** `/api/v1`

## PASO 1 DE 6: Contexto y Objetivo General

**Servicio:** API de Gestión de Contenido (`manudev-cms-api`). Está hecha con FastAPI y PostgreSQL.

**Objetivo:** Con esta API se crean las plantillas y las entradas de mi blog. Cada entrada se escribe por bloques y pasa por borrador, revisión, publicado y archivado. Cuando publico una, la API le avisa al Generador para que vuelva a armar el blog, y las visitas se las pide a la API de Métricas.

**Límites (No hace):**

- No muestra el blog a los lectores. Ellos ven las páginas que sube el Generador.
- No arma ni sube el blog, solo le pide al Generador que lo haga.
- No guarda visitas. Cada vez que se necesitan, se las pide a Métricas.
- No guarda las imágenes en la base de datos. Se suben a Vercel Blob y aquí solo queda la dirección.

**Consumidores:** el panel de administración (React), el Generador, un monitor que revisa si está encendida y, si algún día se conecta, el agente revisor.

## PASO 2 DE 6: Glosario de Sustantivos del Dominio

| Entidad | Definición en este contexto | ID |
|---|---|---|
| `Plantilla` (Template) | Define cómo se ve el blog, qué metadatos pide cada documento y si se puede editar después de publicar. | `template_id` |
| `Documento` (Document) | Una entrada del blog. Se escribe por bloques y va cambiando de estado. | `document_id` |
| `Bloque` (CanvasBlock) | Cada parte del documento: encabezado, párrafo, código, imagen, cita, lista, aviso, sección o separador. | `block_id` |
| `Revision` (ReviewReport) | Observaciones encontradas al mandar un documento a revisión. | `report_id` |
| `Blog` | Ajustes del sitio público: título, descripción, autor, redes y plantilla elegida como tema. Solo hay uno. | No lleva |
| `Construccion` | Estado de la última vez que el Generador armó y subió el blog. Vive en el Generador. | `build_id` |
| `Metricas` (MetricSnapshot) | Visitas de un documento, leídas de la API de Métricas. No se guardan aquí. | `metric_reference_id` |
| `Imagen` | Archivo subido a Vercel Blob. | `pathname` |
| `VistaPrevia` (PreviewSession) | HTML de los bloques mientras se escriben. No se guarda. | `session_id` |
| `Usuario` | Quien entra al panel con correo y contraseña. | `email` |

## PASO 3 DE 6: Modelado de Datos e Invariantes

Símbolos que uso: `!` obligatorio, `?` opcional, `#` solo lectura y `@` no cambia después de crearse.

### Entidad: `Plantilla`

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `template_id` | UUIDv7 | `! # @` | Identificador de la plantilla |
| `name` | String | `!` | Nombre de la plantilla |
| `description` | String | `?` | Para qué sirve |
| `target_type` | Enum | `! @` | Tipo de documento para el que es |
| `is_default` | Boolean | `?` | Si es la plantilla por defecto |
| `allow_published_edit` | Boolean | `! @` | Si sus documentos se pueden editar ya publicados |
| `metadata_contract` | List[1..N] | `!` | Metadatos que pide. Cada uno lleva field_key, expected_type e is_required |
| `layout_structure` | Object | `!` | Diseño del blog: colores, letra, cabecera, etc. |
| `created_at` | Timestamp | `! # @` | Cuándo se creó |

- **Invariante 1:** La última plantilla no se puede borrar, siempre tiene que quedar una.
- **Invariante 2:** Solo puede haber una plantilla por defecto. La primera que se crea queda así sola, y en la base hay un índice único para que no haya dos.
- **Invariante 3:** El nombre no se repite.
- **Invariante 4:** Al borrar una plantilla, sus documentos en `BORRADOR` y `EN_REVISION` pasan a otra en la misma transacción.

### Entidad: `Documento`

**Estados:** `BORRADOR → EN_REVISION → PUBLICADO → ARCHIVADO`. También se permite `BORRADOR → PUBLICADO` y el regreso `EN_REVISION → BORRADOR`.

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `document_id` | UUIDv7 | `! # @` | Identificador del documento |
| `slug` | String | `!` | Parte final de su dirección en el blog |
| `title` | String | `!` | Título |
| `content_type` | Enum | `! @` | Tipo de documento |
| `status` | Enum | `! #` | Estado en el que está |
| `template_id` | UUID | `!` | Plantilla que usa |
| `frozen_template` | Object | `? #` | Copia de la plantilla al publicar |
| `metadata_values` | Object | `?` | Valores de los metadatos que pide la plantilla |
| `canvas_blocks` | List[1..N] | `!` | Bloques del documento |
| `latest_review` | Object | `? #` | Última revisión |
| `updated_at` | Timestamp | `! #` | Última vez que se modificó |
| `published_at` | Timestamp | `? #` | Cuándo se publicó |

- **Invariante 1:** Un documento `PUBLICADO` nunca regresa a `BORRADOR` ni a `EN_REVISION`.
- **Invariante 2:** Un documento `ARCHIVADO` ya no se puede editar ni cambiar de estado.
- **Invariante 3:** Un documento `PUBLICADO` o `ARCHIVADO` no se borra.
- **Invariante 4:** Al publicar se guarda una copia de la plantilla en `frozen_template`, así el documento no se descompone si después se cambia o se borra la plantilla.
- **Invariante 5:** Un `PUBLICADO` solo se edita si su `frozen_template` tiene `allow_published_edit = true`. Aun así, no puede cambiar su slug ni su plantilla.
- **Invariante 6:** Editar un documento `EN_REVISION` lo regresa a `BORRADOR`.
- **Invariante 7:** Para publicar, deben estar llenos todos los metadatos que la plantilla marca como obligatorios.
- **Invariante 8:** El slug no se repite y el `content_type` coincide con el `target_type` de la plantilla.

### Objeto: `Bloque`

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `block_id` | String | `?` | Identificador del bloque. Si no llega, lo genera el sistema |
| `block_type` | Enum | `!` | Tipo de bloque |
| `order_index` | Integer | `!` | Posición en el documento |
| `content_payload` | Object | `!` | Contenido. Cambia según el tipo de bloque |
| `style_config` | Object | `?` | Estilo propio del bloque |

- **Invariante 1:** `order_index` va de 1 a N, sin repetirse ni saltarse números.

### Objeto: `Revision`

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `report_id` | String | `! #` | Identificador de la revisión |
| `findings` | List[0..N] de Object | `!` | Observaciones encontradas |
| `audited_at` | Timestamp | `! #` | Cuándo se revisó |

### Entidad: `Blog`

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `title` | String | `?` | Título del blog |
| `description` | String | `?` | Descripción del blog |
| `author` | String | `?` | Autor |
| `theme_template_id` | UUID | `?` | Plantilla elegida como tema |
| `github_url` | String | `?` | Dirección de GitHub |
| `linkedin_url` | String | `?` | Dirección de LinkedIn |
| `portfolio_url` | String | `?` | Dirección del portafolio |

Todos tienen un valor por defecto.

- **Invariante 1:** `theme_template_id` debe ser una plantilla que exista.
- **Invariante 2:** Las direcciones empiezan con `https://`.

### Entidad: `Usuario`

**Atributos:**

| Atributo | Tipo | Símbolo | Qué es |
|---|---|---|---|
| `email` | String | `!` | Correo con el que entra |
| `nombre` | String | `!` | Nombre de la persona |
| `contraseña` | String | `!` | Se guarda como hash scrypt, nunca en texto, y nunca se devuelve |

- **Invariante 1:** Si la base no tiene usuarios, el primero se crea con `ADMIN_EMAIL` y `ADMIN_PASSWORD` al primer intento de inicio de sesión.

## PASO 4 DE 6: Diccionario de Tipos de Datos

| Campo | Tipo | Formato / Regla | Ejemplo |
|---|---|---|---|
| `template_id` | string | UUIDv7 de 36 caracteres | `01a2348b-cf47-76eb-9eec-714f86729074` |
| `document_id` | string | UUIDv7 de 36 caracteres | `01a23563-218a-7a5c-9506-187b6aa26c1e` |
| `block_id` | string | Texto único dentro del documento | `01a23441-d939-74b6-89dd-967da8819e83` |
| `name` | string | 3 a 80 caracteres, único | `Editorial` |
| `description` | string | Máximo 300 caracteres (200 en Blog) | `Para tutoriales paso a paso` |
| `title` | string | 5 a 200 caracteres | `Mi primera app con Compose` |
| `slug` | string | `^[a-z0-9]+(?:-[a-z0-9]+)*$`, máximo 120, único | `mi-primera-app` |
| `target_type` | string | `DEV_BLOG`, `DEV_DOC` o `LANDING_CV` | `DEV_BLOG` |
| `content_type` | string | Los mismos valores que `target_type` | `DEV_BLOG` |
| `status` | string | `BORRADOR`, `EN_REVISION`, `PUBLICADO` o `ARCHIVADO` | `BORRADOR` |
| `is_default` | boolean | Por defecto `false` | `true` |
| `allow_published_edit` | boolean | `true` o `false` | `false` |
| `metadata_contract` | array | Lista no vacía de reglas | `[{"field_key": "tags", "expected_type": "LIST", "is_required": false}]` |
| `expected_type` | string | `STRING`, `INT`, `FLOAT`, `BOOLEAN` o `LIST` | `LIST` |
| `layout_structure` | object | Estética del blog. Los valores válidos los da `GET /templates/options` | `{"accent": "#2563eb", "header": "centered"}` |
| `frozen_template` | object | Copia de la plantilla al publicar | `{"allow_published_edit": false}` |
| `metadata_values` | object | Se valida contra `metadata_contract` | `{"tags": ["kotlin"]}` |
| `block_type` | string | `HEADING`, `PARAGRAPH`, `CODE`, `IMAGE`, `QUOTE`, `SECTION`, `LIST`, `CALLOUT` o `DIVIDER` | `CODE` |
| `order_index` | integer | Desde 1, sin huecos | `1` |
| `content_payload` | object | Depende del bloque (tabla siguiente) | `{"text": "Hola"}` |
| `findings` | array | Observaciones de la revisión | `[{"order_index": 2, "issue": "Bloque vacío."}]` |
| `views_total` | integer | Vistas en el periodo | `12` |
| `unique_visitors` | integer | Visitantes estimados | `9` |
| `blog_rebuild_requested` | boolean | `true` si el Generador aceptó rearmar el blog | `true` |
| `created_at` | string | ISO 8601 | `2026-12-02T07:09:48Z` |
| `updated_at` | string | ISO 8601 | `2026-12-02T07:09:48Z` |
| `published_at` | string | ISO 8601 o `null` | `2026-12-02T07:09:48Z` |

**Contenido de cada bloque (`content_payload`):**

| Bloque | Campos |
|---|---|
| `HEADING` | `text`, `level` (2 o 3) |
| `PARAGRAPH` | `text` |
| `CODE` | `code`, `language` |
| `IMAGE` | `url`, `alt`, `caption` |
| `QUOTE` | `text`, `author` |
| `SECTION` | `title` |
| `LIST` | `items` (lista de textos), `ordered` |
| `CALLOUT` | `variant` (`info`, `tip`, `warning` o `danger`), `title`, `text` |
| `DIVIDER` | No lleva |

## PASO 5 DE 6: Especificación de Endpoints

**Reglas generales:**

- Todas las rutas piden `Authorization: Bearer <token>`, menos `/disponibilidad` y `/auth/login`. El token es la sesión del panel (JWT de 12 horas) o el token de servicio que usa el Generador.
- `Idempotency-Key` es opcional. Si se repite la misma clave con los mismos datos, se devuelve la respuesta guardada en lugar de repetir la acción. Solo se guardan las respuestas exitosas.
- Los errores siempre tienen la forma `{"error": {"codigo": "...", "mensaje": "..."}}`.
- Los listados usan paginación por cursor: `limit` de 1 a 100 (por defecto 20) y `cursor` con el `next_cursor` de la página anterior.

### A. Plantillas

#### 1. Crear plantilla

- **Ruta:** `POST /api/v1/templates`
- **Actor:** Panel
- **Operación:** Idempotency-Key (24 h).
- **Reglas:** 409 si el `name` ya existe; 422 si `metadata_contract` está vacío.
- **Entra:** `name`, `description?`, `target_type`, `is_default?`, `allow_published_edit`, `metadata_contract[]`, `layout_structure{}`.
- **Sale (201):** `template_id`, `name`, `description`, `target_type`, `is_default`, `allow_published_edit`, `created_at`.

#### 2. Listar plantillas

- **Ruta:** `GET /api/v1/templates`
- **Actor:** Panel
- **Reglas:** 422 si `limit` o `cursor` no son válidos.
- **Entra:** `?target_type`, `?cursor`, `?limit`.
- **Sale (200):** `items[]` (plantillas completas), `next_cursor?`.

#### 3. Actualizar plantilla

- **Ruta:** `PUT /api/v1/templates/{template_id}`
- **Actor:** Panel
- **Reglas:** 404 si no existe; 409 si se intenta cambiar `target_type` o `allow_published_edit`, o si el nombre es de otra; 422 si se le quita `is_default` a la plantilla por defecto.
- **Entra:** `name`, `description?`, `is_default`, `metadata_contract[]`, `layout_structure{}`.
- **Sale (200):** `template_id`, `name`, `description`, `is_default`, `metadata_contract[]`, `layout_structure{}`.

#### 4. Eliminar plantilla

- **Ruta:** `DELETE /api/v1/templates/{template_id}`
- **Actor:** Panel
- **Reglas:** 404 si no existe; 409 si es la última; 422 si la plantilla de respaldo no existe o es de otro tipo. Sin respaldo, se usa la más reciente del mismo tipo y, si no hay, la más reciente de cualquier tipo. Si la borrada era la de por defecto, el respaldo toma su lugar.
- **Entra:** `?fallback_template_id`.
- **Sale (200):** `deleted_template_id`, `reassigned_drafts_count`, `active_fallback_template_id`.

### B. Documentos

#### 5. Crear documento

- **Ruta:** `POST /api/v1/documents`
- **Actor:** Panel
- **Operación:** Idempotency-Key (24 h).
- **Reglas:** 409 si el `slug` ya existe; 422 si la plantilla no existe o es de otro tipo, si un metadato no es del tipo esperado o si el orden de los bloques tiene huecos.
- **Entra:** `title`, `slug`, `content_type`, `template_id`, `metadata_values?{}`, `canvas_blocks[]`.
- **Sale (201):** `document_id`, `status` (`BORRADOR`), `slug`, `template_id`, `updated_at`.

#### 6. Obtener documento

- **Ruta:** `GET /api/v1/documents/{document_id}`
- **Actor:** Panel, Generador
- **Reglas:** 404 si no existe.
- **Entra:** `document_id` (en la ruta).
- **Sale (200):** el documento completo, con bloques, revisión y `frozen_template`.

#### 7. Editar documento

- **Ruta:** `PUT /api/v1/documents/{document_id}`
- **Actor:** Panel
- **Reglas:** 404 si no existe; 409 si está archivado, si está publicado y su plantilla no permite editar, si se intenta cambiar el slug o la plantilla de un publicado, o si el slug es de otro documento; 422 si un publicado queda sin metadatos obligatorios.
- **Entra:** `title`, `slug`, `template_id?`, `metadata_values?{}`, `canvas_blocks[]`.
- **Sale (200/202):** `document_id`, `status`, `updated_at`, `recompilation_triggered`. Es 202 cuando era un publicado y el Generador aceptó rearmar el blog.

#### 8. Vista previa en vivo

- **Ruta:** `GET /api/v1/documents/{document_id}/live-preview?token=` (WebSocket)
- **Actor:** Cliente que admita WebSocket
- **Operación:** La conexión se queda abierta y cada 30 s se revisa que siga viva. No guarda los cambios.
- **Reglas:** Se cierra con 4401 si el token no es válido, 4404 si el documento no existe y 4409 si ya no se puede editar.
- **Entra:** `session_id`, `delta_canvas_blocks[]`, `delta_metadata_values?{}`.
- **Sale:** `session_id`, `rendered_preview_payload`, `sync_timestamp`.

#### 8b. Vista previa por HTTP

- **Ruta:** `POST /api/v1/documents/preview`
- **Actor:** Panel (es la que usa, porque en Vercel no se mantiene la conexión WebSocket)
- **Reglas:** 422 si un bloque no es válido. No guarda nada.
- **Entra:** `title`, `canvas_blocks[]`.
- **Sale (200):** `rendered_preview_payload`, `sync_timestamp`.

#### 9. Mandar a revisión

- **Ruta:** `POST /api/v1/documents/{document_id}/submit-review`
- **Actor:** Panel
- **Operación:** Idempotency-Key (1 h). Con agente externo, 10 s de espera.
- **Reglas:** 404 si no existe; 409 si no está en `BORRADOR`; 422 si no tiene texto.
- **Entra:** `document_id` (en la ruta).
- **Sale (200/202):** `document_id`, `status` (`EN_REVISION`), `latest_review?`. Es 200 con la revisión local y 202 cuando el dictamen lo mandará después el agente externo.

#### 10. Recibir el dictamen del agente

- **Ruta:** `POST /api/v1/documents/{document_id}/review-report`
- **Actor:** Agente revisor
- **Operación:** Idempotency-Key (24 h).
- **Reglas:** 404 si no existe; 409 si el documento no está en `EN_REVISION`.
- **Entra:** `report_id`, `findings[]`, `audited_at`.
- **Sale (200):** `document_id`, `status`, `report_id`, `updated_at`.

#### 11. Publicar

- **Ruta:** `POST /api/v1/documents/{document_id}/publish`
- **Actor:** Panel
- **Operación:** Idempotency-Key (24 h). Espera al Generador hasta 60 s (configurable).
- **Reglas:** 404 si no existe; 409 si no está en `BORRADOR` ni `EN_REVISION`, o si la revisión tiene observaciones y no se confirmó; 422 si faltan metadatos obligatorios.
- **Entra:** `override_review_warnings?` (por defecto `false`).
- **Sale (200/202):** `document_id`, `status` (`PUBLICADO`), `frozen_template{}`, `published_at`, `blog_rebuild_requested`. Si el Generador no responde, el documento queda publicado y se contesta 200 con `blog_rebuild_requested = false`.

#### 12. Archivar

- **Ruta:** `POST /api/v1/documents/{document_id}/archive`
- **Actor:** Panel
- **Operación:** Idempotency-Key (24 h). Pide rearmar el blog para quitar la entrada.
- **Reglas:** 404 si no existe; 409 si no está `PUBLICADO`.
- **Entra:** `document_id` (en la ruta).
- **Sale (200):** `document_id`, `status` (`ARCHIVADO`), `updated_at`.

#### 13. Eliminar borrador

- **Ruta:** `DELETE /api/v1/documents/{document_id}`
- **Actor:** Panel
- **Reglas:** 404 si no existe; 409 si está `PUBLICADO` o `ARCHIVADO`.
- **Entra:** `document_id` (en la ruta).
- **Sale (204):** sin cuerpo.

#### 14. Métricas de un documento

- **Ruta:** `GET /api/v1/documents/{document_id}/metrics`
- **Actor:** Panel
- **Operación:** Se le pregunta a la API de Métricas, con 15 s de espera. No se guarda la respuesta.
- **Reglas:** 404 si no existe; 409 si nunca se ha publicado; 422 si el rango de fechas está al revés; 504 si Métricas no responde a tiempo.
- **Entra:** `?date_from`, `?date_to` (por defecto, los últimos 30 días).
- **Sale (200):** `document_id`, `metric_reference_id`, `desde`, `hasta`, `views_total`, `unique_visitors`. Los campos `avg_dwell_time_sec`, `bounce_rate_bp`, `conversion_rate_bp`, `ad_impressions` y `post_lifecycle_stage` llegan en `null`, porque Métricas todavía no los mide.

#### 15. Listar documentos

- **Ruta:** `GET /api/v1/documents`
- **Actor:** Panel, Generador
- **Reglas:** 422 si `limit` o `cursor` no son válidos.
- **Entra:** `?status`, `?content_type`, `?q` (busca en título y slug), `?tag`, `?cursor`, `?limit`.
- **Sale (200):** `items[]` (versión corta, sin bloques), `next_cursor?`.

#### 16. Duplicar documento

- **Ruta:** `POST /api/v1/documents/{document_id}/duplicate`
- **Actor:** Panel
- **Reglas:** 404 si no existe; 422 si su plantilla ya no existe.
- **Entra:** `document_id` (en la ruta).
- **Sale (201):** los datos del nuevo `BORRADOR`, con el slug terminado en `-copia`.

### C. Apariencia y blog

| # | Ruta | Actor | Qué hace | Sale |
|---|---|---|---|---|
| 17 | `GET /templates/presets` | Panel | Cuatro plantillas de ejemplo | 200 lista |
| 18 | `GET /templates/options` | Panel | Valores por defecto y opciones de `layout_structure` | 200 objeto |
| 19 | `POST /templates/css` | Panel | CSS del blog para un `layout_structure` | 200 `text/css` |
| 20 | `GET /blog` | Panel, Generador | Ajustes del blog | 200 `Blog` |
| 21 | `PUT /blog` | Panel | Guarda los ajustes y el tema; 422 si la plantilla no existe o una dirección no es `https` | 200 `Blog` |
| 22 | `GET /blog/theme` | Generador | Tema elegido, ya completo | 200 objeto |
| 23 | `GET /blog/theme.css` | Generador | CSS del tema elegido | 200 `text/css` |
| 24 | `POST /blog/builds` | Panel | Pide armar y subir el blog; 502, 503 o 504 si falla el Generador | 202 `Construccion` |
| 25 | `GET /blog/builds/latest` | Panel | Estado de la última construcción: `EN_PROCESO`, `LISTO` o `FALLO` | 200 `Construccion` o `null` |
| 26 | `GET /blog/metrics` | Panel | Visitas por día, por página y por origen (`?days`, de 1 a 365) | 200 objeto |

### D. Sesión, imágenes y disponibilidad

| # | Ruta | Actor | Qué hace | Sale |
|---|---|---|---|---|
| 27 | `POST /auth/login` | Panel | Entra con `email` y `password`; 401 si alguno es incorrecto, sin decir cuál | 200 `access_token`, `token_type`, `expires_at`, `usuario` |
| 28 | `GET /auth/me` | Panel | Quién tiene la sesión | 200 `email`, `nombre` |
| 29 | `POST /uploads` | Panel | Sube una imagen PNG, JPG, WEBP, GIF o SVG de hasta 4 MB (campo `archivo`); 413 si pesa más y 415 si es de otro tipo | 201 `url`, `pathname`, `size` |
| 30 | `GET /disponibilidad` | Monitor | Revisa la API y PostgreSQL, sin token; 503 si la base no responde | 200 `estado`, `base_de_datos` |

### Catálogo de errores

| HTTP | Cuándo | Códigos |
|---|---|---|
| 401 | Falta la sesión o no es válida | `token_faltante`, `token_invalido`, `credenciales_invalidas` |
| 404 | No existe | `documento_no_encontrado`, `plantilla_no_encontrada`, `ruta_no_encontrada` |
| 405 | Método equivocado | `metodo_no_permitido` |
| 409 | Choca con una regla o con el estado | `nombre_duplicado`, `slug_duplicado`, `atributo_inmutable`, `ultima_plantilla`, `documento_archivado`, `publicacion_bloqueada`, `plantilla_congelada`, `slug_congelado`, `estado_no_revisable`, `no_esta_en_revision`, `estado_no_publicable`, `revision_con_observaciones`, `solo_publicados`, `borrado_prohibido`, `sin_metricas` |
| 413 / 415 | Imagen no aceptada | `imagen_muy_pesada`, `tipo_no_permitido` |
| 422 | Datos mal formados | `parametro_invalido`, `cursor_invalido`, `plantilla_no_encontrada`, `plantilla_incompatible`, `plantilla_por_defecto_requerida`, `fallback_invalido`, `fallback_incompatible`, `metadato_invalido`, `metadatos_incompletos`, `orden_invalido`, `bloque_repetido`, `bloque_invalido`, `sin_texto`, `url_invalida`, `rango_invalido`, `idempotency_key_invalida`, `idempotency_key_en_uso` |
| 502 | Otro servicio contestó con error | `generador_error`, `metricas_error`, `revisor_error`, `blob_error` |
| 503 | No se pudo conectar o falta configurar | `base_de_datos_no_disponible`, `generador_no_disponible`, `metricas_no_disponible`, `revisor_no_disponible`, `blob_no_disponible`, `imagenes_no_configuradas` |
| 504 | Otro servicio tardó demasiado | `generador_sin_respuesta`, `metricas_sin_respuesta` |

## PASO 6 DE 6: Tabla de Relevo y Priorización

| Vecino | Rol | Obligación impuesta | Prio |
|---|---|---|---|
| **PostgreSQL (Neon)** | Soporte | Guardar plantillas, documentos, usuarios y ajustes del blog. | 1 |
| **Panel de administración** | Consumidor / Productor | Iniciar sesión, mandar `Idempotency-Key` al crear, revisar, publicar y archivar, y respetar los bloqueos de edición. | 1 |
| **Generador** | Consumidor / Worker | Aceptar la petición con 202, leer lo publicado con el token de servicio, armar el blog, subirlo e informar su estado. | 2 |
| **API de Métricas** | Soporte | Responder las visitas por slug y del blog completo en menos de 15 s. | 2 |
| **Vercel Blob** | Soporte | Guardar las imágenes y devolver su dirección pública. | 3 |
| **Agente revisor** | Productor (opcional) | Recibir el documento y mandar su dictamen a la ruta 10. Si no está configurado, el CMS hace una revisión local. | 3 |

## Anexo A: Cómo está organizado el código

El proyecto está separado por capas y cada una tiene su carpeta:

- `controllers/` recibe la petición HTTP, llama al service y regresa la respuesta.
- `services/` revisa los datos y aplica las invariantes del Paso 3.
- `repositories/` lee y guarda en PostgreSQL, o llama a los otros servicios.
- `models/` tiene cómo son los datos, con un archivo por entidad.

Una petición siempre va del controller al service y del service al repository. Por ejemplo, cuando publico una entrada, `PublicacionController` recibe la petición y se la pasa a `PublicacionService`, que revisa el estado y los metadatos y guarda la copia de la plantilla. Después `DocumentoRepository` guarda el documento y `GeneradorRepository` pide que se arme el blog.

Las tablas son `plantillas`, `documentos`, `usuarios`, `ajustes_blog` y `claves_idempotencia`, y están en `db/esquema.sql`.

## Anexo B: Qué cambió del diseño original

- **Agente revisor:** en el diseño era un servicio externo, pero todavía no existe. Mientras tanto el CMS hace una revisión sencilla: busca bloques vacíos, espacios dobles, palabras repetidas, imágenes sin `alt`, código sin lenguaje y si faltan encabezados. Si se llena `REVISOR_URL`, se usa el externo.
- **Vista previa:** iba a estar en un servidor aparte que tampoco existe, así que el mismo CMS convierte los bloques a HTML. También agregué la ruta 8b por HTTP, porque el panel va en Vercel y ahí no se mantiene la conexión del WebSocket.
- **Publicar:** antes se mandaba el documento al Generador. Ahora solo se le avisa y él lee todo lo publicado, porque la portada y el RSS también cambian con cada entrada.
- **Métricas:** el rebote, la conversión y los anuncios llegan en `null`, porque la API de Métricas no los mide.
