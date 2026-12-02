"""Vista previa en vivo: aplica los cambios que manda la consola y devuelve el HTML, sin guardar nada."""
import html

from pydantic import ValidationError
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.util import ClassNotFound

from config.errores import ErrorAPI
from models.Documento import Bloque, Documento, EstadoDocumento, TipoBloque


def _e(valor) -> str:
    return html.escape(str(valor or ""))


def codigo_con_colores(codigo: str, lenguaje: str) -> str:
    """Resaltado de sintaxis como en un editor. Los colores los pone el CSS del tema (clase "resaltado")."""
    try:
        lexer = get_lexer_by_name(lenguaje) if lenguaje else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    barra = f'<div class="codigo-barra"><span>{_e(lenguaje) or "código"}</span></div>'
    return f'<div class="codigo">{barra}{highlight(codigo, lexer, HtmlFormatter(cssclass="resaltado"))}</div>'


def bloque_a_html(bloque: Bloque) -> str:
    c, tipo = bloque.content_payload, bloque.block_type
    if tipo == TipoBloque.HEADING:
        nivel = min(max(int(c.get("level", 2)), 1), 6)
        return f"<h{nivel}>{_e(c.get('text'))}</h{nivel}>"
    if tipo == TipoBloque.PARAGRAPH:
        return f"<p>{_e(c.get('text'))}</p>"
    if tipo == TipoBloque.CODE:
        return codigo_con_colores(str(c.get("code") or ""), str(c.get("language") or ""))
    if tipo == TipoBloque.IMAGE:
        pie = f"<figcaption>{_e(c.get('caption'))}</figcaption>" if c.get("caption") else ""
        return f'<figure><img src="{_e(c.get("url"))}" alt="{_e(c.get("alt"))}" loading="lazy">{pie}</figure>'
    if tipo == TipoBloque.QUOTE:
        autor = f"<cite>— {_e(c.get('author'))}</cite>" if c.get("author") else ""
        return f"<blockquote><p>{_e(c.get('text'))}</p>{autor}</blockquote>"
    if tipo == TipoBloque.SECTION:
        return f'<h2 class="seccion">{_e(c.get("title"))}</h2>'
    if tipo == TipoBloque.LIST:
        etiqueta = "ol" if c.get("ordered") else "ul"
        return f"<{etiqueta}>{''.join(f'<li>{_e(i)}</li>' for i in c.get('items', []) if str(i).strip())}</{etiqueta}>"
    if tipo == TipoBloque.CALLOUT:
        titulo = f"<strong>{_e(c.get('title'))}</strong>" if c.get("title") else ""
        return f'<aside class="aviso aviso-{_e(c.get("variant", "info"))}">{titulo}<p>{_e(c.get("text"))}</p></aside>'
    return "<hr>"


def renderizar_bloques(titulo: str, bloques: list[Bloque]) -> str:
    # Misma estructura que una entrada del blog (cabecera + cuerpo), para que el tema se aplique igual
    cuerpo = "\n".join(bloque_a_html(b) for b in sorted(bloques, key=lambda b: b.order_index))
    return (f'<article><header class="entrada-cabecera"><h1>{_e(titulo)}</h1></header>'
            f'<div class="cuerpo">\n{cuerpo}\n</div></article>')


def renderizar(doc: Documento) -> str:
    return renderizar_bloques(doc.title, doc.canvas_blocks)


def se_puede_editar(doc: Documento) -> bool:
    if doc.status == EstadoDocumento.ARCHIVADO:
        return False
    if doc.status == EstadoDocumento.PUBLICADO:
        return bool((doc.frozen_template or {}).get("allow_published_edit"))
    return True


def aplicar_cambios(doc: Documento, bloques_cambiados: list[dict], metadata_cambiada: dict | None) -> Documento:
    """Un bloque con block_id conocido se reemplaza; uno con block_id nuevo se agrega.
    Para quitar un bloque se manda {"block_id": "...", "deleted": true}."""
    por_id = {b.block_id: b for b in doc.canvas_blocks}
    try:
        for cambio in bloques_cambiados:
            if cambio.get("deleted"):
                por_id.pop(cambio.get("block_id"), None)
            else:
                bloque = Bloque(**cambio)
                por_id[bloque.block_id] = bloque
    except ValidationError as e:
        raise ErrorAPI(422, "bloque_invalido", str(e.errors()[0]["msg"]))
    bloques = sorted(por_id.values(), key=lambda b: b.order_index)
    metadata = {**doc.metadata_values, **(metadata_cambiada or {})}
    return doc.model_copy(update={"canvas_blocks": bloques, "metadata_values": metadata})
