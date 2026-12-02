-- Tablas del CMS de manu.dev. Se ejecuta al arrancar; IF NOT EXISTS evita borrar lo que ya hay.

CREATE TABLE IF NOT EXISTS plantillas (
    template_id          UUID PRIMARY KEY,
    name                 TEXT NOT NULL UNIQUE,
    target_type          TEXT NOT NULL CHECK (target_type IN ('DEV_BLOG', 'DEV_DOC', 'LANDING_CV')),
    is_default           BOOLEAN NOT NULL DEFAULT FALSE,
    allow_published_edit BOOLEAN NOT NULL,
    metadata_contract    JSONB NOT NULL,
    layout_structure     JSONB NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL
);

-- Agregada después: la explicación de la plantilla que se ve en el panel
ALTER TABLE plantillas ADD COLUMN IF NOT EXISTS description TEXT NOT NULL DEFAULT '';

-- Invariante: solo una plantilla puede ser la plantilla por defecto
CREATE UNIQUE INDEX IF NOT EXISTS una_plantilla_por_defecto ON plantillas (is_default) WHERE is_default;

CREATE TABLE IF NOT EXISTS documentos (
    document_id     UUID PRIMARY KEY,
    slug            TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    content_type    TEXT NOT NULL CHECK (content_type IN ('DEV_BLOG', 'DEV_DOC', 'LANDING_CV')),
    status          TEXT NOT NULL CHECK (status IN ('BORRADOR', 'EN_REVISION', 'PUBLICADO', 'ARCHIVADO')),
    -- Sin llave foránea a propósito: un documento publicado conserva el id de su plantilla
    -- aunque la plantilla se borre (para eso guarda su copia en frozen_template)
    template_id     UUID NOT NULL,
    frozen_template JSONB,
    metadata_values JSONB NOT NULL DEFAULT '{}',
    canvas_blocks   JSONB NOT NULL,
    latest_review   JSONB,
    updated_at      TIMESTAMPTZ NOT NULL,
    published_at    TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS documentos_por_plantilla ON documentos (template_id);

-- Usuarios del panel (por ahora solo tú). La contraseña se guarda como hash scrypt, nunca en texto
CREATE TABLE IF NOT EXISTS usuarios (
    email          TEXT PRIMARY KEY,
    nombre         TEXT NOT NULL,
    hash_contrasena TEXT NOT NULL,
    creado_en      TIMESTAMPTZ NOT NULL
);

-- Ajustes del blog público (una sola fila): título, tema, redes...
CREATE TABLE IF NOT EXISTS ajustes_blog (
    id    INTEGER PRIMARY KEY CHECK (id = 1),
    datos JSONB NOT NULL
);

-- Para el buscador del panel
CREATE INDEX IF NOT EXISTS documentos_por_etiquetas ON documentos USING GIN ((metadata_values -> 'tags'));

-- Respuestas guardadas por Idempotency-Key: si la consola reintenta, recibe la misma respuesta
CREATE TABLE IF NOT EXISTS claves_idempotencia (
    clave         TEXT NOT NULL,
    ruta          TEXT NOT NULL,
    huella_cuerpo TEXT NOT NULL,
    estado_http   INTEGER NOT NULL,
    respuesta     JSONB,
    expira_en     TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (clave, ruta)
);
