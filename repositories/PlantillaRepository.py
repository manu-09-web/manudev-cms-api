from uuid import UUID

from psycopg.types.json import Jsonb

from config.basedatos import conexion
from models.Plantilla import Plantilla

COLUMNAS = ("template_id, name, description, target_type, is_default, allow_published_edit, "
            "metadata_contract, layout_structure, created_at")


def _a_plantilla(fila: dict) -> Plantilla:
    return Plantilla(**{**fila, "template_id": str(fila["template_id"])})


class PlantillaRepository:

    def crear(self, plantilla: Plantilla) -> None:
        with conexion() as con:
            if plantilla.is_default:
                con.execute("UPDATE plantillas SET is_default = FALSE WHERE is_default")
            con.execute(
                f"INSERT INTO plantillas ({COLUMNAS}) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (UUID(plantilla.template_id), plantilla.name, plantilla.description, plantilla.target_type.value, plantilla.is_default,
                 plantilla.allow_published_edit, Jsonb(plantilla.model_dump(mode="json")["metadata_contract"]),
                 Jsonb(plantilla.layout_structure), plantilla.created_at),
            )

    def obtener(self, template_id: str) -> Plantilla | None:
        with conexion() as con:
            fila = con.execute(f"SELECT {COLUMNAS} FROM plantillas WHERE template_id = %s",
                               (UUID(template_id),)).fetchone()
        return _a_plantilla(fila) if fila else None

    def obtener_por_nombre(self, name: str) -> Plantilla | None:
        with conexion() as con:
            fila = con.execute(f"SELECT {COLUMNAS} FROM plantillas WHERE name = %s", (name,)).fetchone()
        return _a_plantilla(fila) if fila else None

    def listar(self, target_type: str | None, cursor: str | None, limite: int) -> list[Plantilla]:
        # Paginación por cursor: el cursor es el último template_id de la página anterior
        condiciones, valores = [], []
        if target_type:
            condiciones.append("target_type = %s")
            valores.append(target_type)
        if cursor:
            condiciones.append("template_id > %s")
            valores.append(UUID(cursor))
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        with conexion() as con:
            filas = con.execute(f"SELECT {COLUMNAS} FROM plantillas {donde} ORDER BY template_id LIMIT %s",
                                (*valores, limite)).fetchall()
        return [_a_plantilla(f) for f in filas]

    def contar(self) -> int:
        with conexion() as con:
            return con.execute("SELECT count(*) AS total FROM plantillas").fetchone()["total"]

    def la_mas_reciente(self, excluir_id: str, target_type: str | None = None) -> Plantilla | None:
        filtro, valores = "", [UUID(excluir_id)]
        if target_type:
            filtro = "AND target_type = %s"
            valores.append(target_type)
        with conexion() as con:
            fila = con.execute(
                f"SELECT {COLUMNAS} FROM plantillas WHERE template_id <> %s {filtro} "
                "ORDER BY created_at DESC LIMIT 1", valores).fetchone()
        return _a_plantilla(fila) if fila else None

    def actualizar(self, plantilla: Plantilla) -> None:
        with conexion() as con:
            if plantilla.is_default:
                con.execute("UPDATE plantillas SET is_default = FALSE WHERE is_default AND template_id <> %s",
                            (UUID(plantilla.template_id),))
            con.execute(
                "UPDATE plantillas SET name = %s, description = %s, is_default = %s, metadata_contract = %s, "
                "layout_structure = %s WHERE template_id = %s",
                (plantilla.name, plantilla.description, plantilla.is_default, Jsonb(plantilla.model_dump(mode="json")["metadata_contract"]),
                 Jsonb(plantilla.layout_structure), UUID(plantilla.template_id)),
            )

    def eliminar_y_reasignar(self, template_id: str, destino_id: str, pasar_por_defecto: bool) -> int:
        """Borra la plantilla y mueve sus borradores y documentos en revisión a la plantilla destino.
        Todo en una transacción: o se hace completo o no se hace nada."""
        with conexion() as con:
            reasignados = con.execute(
                "UPDATE documentos SET template_id = %s "
                "WHERE template_id = %s AND status IN ('BORRADOR', 'EN_REVISION')",
                (UUID(destino_id), UUID(template_id))).rowcount
            con.execute("DELETE FROM plantillas WHERE template_id = %s", (UUID(template_id),))
            if pasar_por_defecto:
                con.execute("UPDATE plantillas SET is_default = TRUE WHERE template_id = %s", (UUID(destino_id),))
        return reasignados
