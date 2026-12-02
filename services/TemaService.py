"""El tema del blog: convierte el layout_structure de una plantilla en el CSS del blog público.
Es la única fuente del CSS: lo usan el Generador (al armar el blog) y el panel (en la vista previa).

La plantilla tiene dos niveles, como en la vista del profe:
1. Estética general: colores, tipografías, tamaño, ancho, esquinas, espaciado y cabecera.
2. Estilo de cada bloque: encabezados, primer párrafo, avisos, código, listas, citas, imágenes y separadores."""
import re
from pygments.formatters import HtmlFormatter
from pygments.styles import get_all_styles

COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")

# Tipografías disponibles: nombre en Google Fonts y CSS que se usa
FUENTES = {
    "inter": ("Inter", "'Inter', system-ui, sans-serif"),
    "jakarta": ("Plus Jakarta Sans", "'Plus Jakarta Sans', system-ui, sans-serif"),
    "space-grotesk": ("Space Grotesk", "'Space Grotesk', system-ui, sans-serif"),
    "ibm-plex-sans": ("IBM Plex Sans", "'IBM Plex Sans', system-ui, sans-serif"),
    "geist": ("Geist", "'Geist', system-ui, sans-serif"),
    "newsreader": ("Newsreader", "'Newsreader', Georgia, serif"),
    "lora": ("Lora", "'Lora', Georgia, serif"),
    "merriweather": ("Merriweather", "'Merriweather', Georgia, serif"),
}
FUENTES_CODIGO = {
    "jetbrains-mono": ("JetBrains Mono", "'JetBrains Mono', ui-monospace, monospace"),
    "fira-code": ("Fira Code", "'Fira Code', ui-monospace, monospace"),
    "ibm-plex-mono": ("IBM Plex Mono", "'IBM Plex Mono', ui-monospace, monospace"),
    "geist-mono": ("Geist Mono", "'Geist Mono', ui-monospace, monospace"),
}
# Plantillas viejas guardaban sans / serif / mono
FUENTES_ANTERIORES = {"sans": "geist", "serif": "newsreader", "mono": "space-grotesk"}

# Fondo, superficie, texto, texto suave y borde, en claro y en oscuro
PALETAS = {
    "neutral": {"claro": ("#ffffff", "#f8fafc", "#0f172a", "#475569", "#e2e8f0"),
                "oscuro": ("#0b0b0f", "#131318", "#e4e4e7", "#a1a1aa", "#27272a")},
    "calida": {"claro": ("#fffdf9", "#f3f5f1", "#1c1917", "#57534e", "#e7e5e4"),
               "oscuro": ("#14110f", "#1c1917", "#e7e5e4", "#a8a29e", "#2e2925")},
    "fria": {"claro": ("#fbfcfe", "#eef2f9", "#0f172a", "#334155", "#cbd5e1"),
             "oscuro": ("#070a0f", "#0f141c", "#e2e8f0", "#94a3b8", "#1e293b")},
}

# Fondo, barra y borde del bloque de código
SUPERFICIES_CODIGO = {
    "pizarra": ("#0f172a", "#1e293b", "#334155"),
    "medianoche": ("#09090b", "#18181b", "#27272a"),
    "esmeralda": ("#042f2e", "#115e59", "#0f766e"),
    "papel": ("#f8fafc", "#e2e8f0", "#cbd5e1"),
}

ESPACIADOS = {"compacto": "0.9em", "comodo": "1.25em", "amplio": "1.7em"}
ANCHOS = {"narrow": 680, "normal": 760, "wide": 860}
RADIOS = {"none": 0, "small": 8, "large": 16}

TEMA_BASE = {
    # Nivel 1: estética general
    "accent": "#2563eb",
    "mode": "auto",              # auto (según el sistema) | claro | oscuro
    "palette": "neutral",        # grises para el modo oscuro (y para el claro si no hay colores propios)
    "bg": None, "surface": None, "text": None, "text_soft": None, "border": None,  # colores propios del modo claro
    "font_heading": "jakarta",
    "font_body": "inter",
    "font_code": "jetbrains-mono",
    "font_size": 16,
    "line_height": 1.75,
    "width": 760,                # px del texto (o narrow / normal / wide)
    "radius": 12,                # px de las esquinas (o none / small / large)
    "density": "comodo",         # compacto | comodo | amplio
    "header": "centered",        # minimal | centered | banner | split
    "layout": "list",            # inicio: list | cards | magazine
    "badge": "",                 # etiqueta en la cabecera de cada entrada (si está vacía, la primera etiqueta)
    "show_reading_time": True,
    "show_tags": True,
    "show_toc": False,
    # Nivel 2: estilo de cada bloque
    "h2_style": "bottom-rule",   # clean | bottom-rule | left-accent | numbered
    "paragraph_style": "standard",  # primer párrafo: standard | dropcap | lead
    "callout_style": "left-bar",  # left-bar | outlined | soft-tint | banner
    "code_surface": "pizarra",   # pizarra | medianoche | esmeralda | papel
    "code_theme": "github-dark",  # colores de la sintaxis (Pygments)
    "code_bar": True,            # barra superior con el lenguaje
    "list_style": "accent-dot",  # disc | accent-dot | check | steps
    "quote_style": "left-border",  # left-border | editorial-mark | centered-serif | card
    "image_frame": "bordered",   # clean | bordered | elevated | rounded
    "divider_style": "solid",    # solid | dashed | dots | fade
}

OPCIONES = {
    "mode": ["auto", "claro", "oscuro"],
    "palette": ["neutral", "calida", "fria"],
    "font_heading": list(FUENTES),
    "font_body": list(FUENTES),
    "font_code": list(FUENTES_CODIGO),
    "density": list(ESPACIADOS),
    "header": ["minimal", "centered", "banner", "split"],
    "layout": ["list", "cards", "magazine"],
    "h2_style": ["clean", "bottom-rule", "left-accent", "numbered"],
    "paragraph_style": ["standard", "dropcap", "lead"],
    "callout_style": ["left-bar", "outlined", "soft-tint", "banner"],
    "code_surface": list(SUPERFICIES_CODIGO),
    "list_style": ["disc", "accent-dot", "check", "steps"],
    "quote_style": ["left-border", "editorial-mark", "centered-serif", "card"],
    "image_frame": ["clean", "bordered", "elevated", "rounded"],
    "divider_style": ["solid", "dashed", "dots", "fade"],
}
RANGOS = {"font_size": (14, 19), "line_height": (1.4, 2.0), "width": (600, 960), "radius": (0, 24)}
BOOLEANOS = {"show_reading_time", "show_tags", "show_toc", "code_bar"}
COLORES = {"accent", "bg", "surface", "text", "text_soft", "border"}

TEMAS_DE_CODIGO = ["github-dark", "one-dark", "dracula", "nord", "monokai", "material",
                   "friendly", "xcode", "solarized-light"]

_REGIONES = ["header", "main_canvas", "footer"]

# Inspiradas en los cuatro estilos de la vista del profe (Editorial Minimal, Tech Terminal,
# Revista Moderna y Documentación Clara), con los valores de manu.dev
PRESETS = [
    {
        "key": "editorial",
        "name": "Editorial",
        "description": "Lienzo limpio y sereno con títulos en Plus Jakarta Sans, encabezados subrayados y código oscuro. "
                       "Para tutoriales y explicaciones paso a paso.",
        "layout_structure": {"regions": _REGIONES, "accent": "#2563eb", "mode": "claro", "palette": "fria",
                             "bg": "#ffffff", "surface": "#f4f6fa", "text": "#111827", "text_soft": "#4b5563",
                             "border": "#dfe3ea", "font_heading": "jakarta", "font_body": "inter",
                             "font_code": "jetbrains-mono", "font_size": 16, "line_height": 1.75, "width": 760,
                             "radius": 12, "density": "comodo", "header": "centered", "layout": "list",
                             "badge": "Tutorial", "show_reading_time": True, "show_tags": True, "show_toc": True,
                             "h2_style": "bottom-rule", "paragraph_style": "standard", "callout_style": "left-bar",
                             "code_surface": "pizarra", "code_theme": "github-dark", "code_bar": True,
                             "list_style": "accent-dot", "quote_style": "left-border", "image_frame": "bordered",
                             "divider_style": "solid"},
        "metadata_contract": [{"field_key": "description", "expected_type": "STRING", "is_required": True},
                              {"field_key": "tags", "expected_type": "LIST", "is_required": False}],
    },
    {
        "key": "terminal",
        "name": "Terminal",
        "description": "Precisa y técnica: Space Grotesk, cabecera tipo banner, acento violeta y código protagonista "
                       "en fondo medianoche. Para notas de ingeniería y despliegues.",
        "layout_structure": {"regions": _REGIONES, "accent": "#7c3aed", "mode": "claro", "palette": "fria",
                             "bg": "#fbfcfe", "surface": "#eef2f9", "text": "#0f172a", "text_soft": "#334155",
                             "border": "#cbd5e1", "font_heading": "space-grotesk", "font_body": "ibm-plex-sans",
                             "font_code": "fira-code", "font_size": 15, "line_height": 1.68, "width": 820,
                             "radius": 8, "density": "compacto", "header": "banner", "layout": "cards",
                             "badge": "Notas de ingeniería", "show_reading_time": True, "show_tags": True,
                             "show_toc": True, "h2_style": "left-accent", "paragraph_style": "standard",
                             "callout_style": "outlined", "code_surface": "medianoche", "code_theme": "one-dark",
                             "code_bar": True, "list_style": "check", "quote_style": "card",
                             "image_frame": "bordered", "divider_style": "dashed"},
        "metadata_contract": [{"field_key": "description", "expected_type": "STRING", "is_required": False},
                              {"field_key": "tags", "expected_type": "LIST", "is_required": False}],
    },
    {
        "key": "revista",
        "name": "Revista",
        "description": "Cálida y editorial: títulos serif Newsreader, letra capital en el primer párrafo, citas con "
                       "comillas grandes e imágenes elevadas. Portada con la entrada más nueva en grande.",
        "layout_structure": {"regions": _REGIONES, "accent": "#059669", "mode": "claro", "palette": "calida",
                             "bg": "#fffdf9", "surface": "#f3f5f1", "text": "#1c1917", "text_soft": "#57534e",
                             "border": "#e7e5e4", "font_heading": "newsreader", "font_body": "inter",
                             "font_code": "jetbrains-mono", "font_size": 17, "line_height": 1.82, "width": 740,
                             "radius": 16, "density": "amplio", "header": "split", "layout": "magazine",
                             "badge": "Proyecto", "show_reading_time": True, "show_tags": True, "show_toc": False,
                             "h2_style": "clean", "paragraph_style": "dropcap", "callout_style": "soft-tint",
                             "code_surface": "pizarra", "code_theme": "github-dark", "code_bar": True,
                             "list_style": "accent-dot", "quote_style": "editorial-mark", "image_frame": "elevated",
                             "divider_style": "dots"},
        "metadata_contract": [{"field_key": "description", "expected_type": "STRING", "is_required": True},
                              {"field_key": "cover_url", "expected_type": "STRING", "is_required": False},
                              {"field_key": "tags", "expected_type": "LIST", "is_required": False}],
    },
    {
        "key": "documentacion",
        "name": "Documentación",
        "description": "Escaneable y directa: índice al inicio, encabezados numerados, pasos enumerados y código en "
                       "fondo claro. Para guías de referencia y apuntes de clase.",
        "layout_structure": {"regions": _REGIONES, "accent": "#ea580c", "mode": "claro", "palette": "neutral",
                             "bg": "#ffffff", "surface": "#f8fafc", "text": "#0f172a", "text_soft": "#475569",
                             "border": "#e2e8f0", "font_heading": "inter", "font_body": "inter",
                             "font_code": "ibm-plex-mono", "font_size": 15, "line_height": 1.65, "width": 860,
                             "radius": 10, "density": "compacto", "header": "minimal", "layout": "list",
                             "badge": "Guía", "show_reading_time": True, "show_tags": True, "show_toc": True,
                             "h2_style": "numbered", "paragraph_style": "lead", "callout_style": "banner",
                             "code_surface": "papel", "code_theme": "friendly", "code_bar": True,
                             "list_style": "steps", "quote_style": "card", "image_frame": "clean",
                             "divider_style": "fade"},
        "metadata_contract": [{"field_key": "description", "expected_type": "STRING", "is_required": False},
                              {"field_key": "tags", "expected_type": "LIST", "is_required": False}],
    },
]


def _numero(valor, minimo: float, maximo: float) -> float | None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return min(max(valor, minimo), maximo)


def normalizar(layout: dict | None) -> dict:
    """Mezcla el layout_structure con los valores por defecto y descarta lo que no sea válido."""
    tema = dict(TEMA_BASE)
    estilos = set(get_all_styles())
    for clave, valor in (layout or {}).items():
        if clave in ("font_heading", "font_body") and valor in FUENTES_ANTERIORES:
            tema[clave] = FUENTES_ANTERIORES[valor]
        elif clave in COLORES and isinstance(valor, str) and COLOR.match(valor):
            tema[clave] = valor
        elif clave in OPCIONES and valor in OPCIONES[clave]:
            tema[clave] = valor
        elif clave == "width" and valor in ANCHOS:
            tema[clave] = ANCHOS[valor]
        elif clave == "radius" and valor in RADIOS:
            tema[clave] = RADIOS[valor]
        elif clave in RANGOS and _numero(valor, *RANGOS[clave]) is not None:
            tema[clave] = _numero(valor, *RANGOS[clave])
        elif clave == "code_theme" and valor in estilos:
            tema[clave] = valor
        elif clave in BOOLEANOS and isinstance(valor, bool):
            tema[clave] = valor
        elif clave == "badge" and isinstance(valor, str):
            tema[clave] = valor[:40]
    return tema


def url_fuentes(tema: dict) -> str:
    familias = {FUENTES[tema["font_heading"]][0], FUENTES[tema["font_body"]][0], FUENTES_CODIGO[tema["font_code"]][0]}
    partes = []
    for familia in sorted(familias):
        # Las serif se piden también en cursiva (para citas)
        ejes = "ital,wght@0,400;0,600;0,700;1,400" if familia in ("Newsreader", "Lora", "Merriweather") else "wght@400;500;600;700"
        partes.append(f"family={familia.replace(' ', '+')}:{ejes}")
    return "https://fonts.googleapis.com/css2?" + "&".join(partes) + "&display=swap"


def _variables(t: dict, modo: str) -> str:
    fondo, superficie, texto, suave, borde = PALETAS[t["palette"]][modo]
    if modo == "claro":
        fondo, superficie = t["bg"] or fondo, t["surface"] or superficie
        texto, suave, borde = t["text"] or texto, t["text_soft"] or suave, t["border"] or borde
    return (f"--fondo:{fondo};--superficie:{superficie};--texto:{texto};--suave:{suave};--borde:{borde};"
            f"--acento:{t['accent']};--acento-suave:{t['accent']}1f;color-scheme:{'dark' if modo == 'oscuro' else 'light'};")


def _css_bloques(t: dict) -> str:
    """Las reglas del nivel 2: solo se escribe la variante elegida de cada bloque."""
    reglas = []
    h2 = {
        "clean": "",
        "bottom-rule": ".cuerpo h2 { padding-bottom: 6px; border-bottom: 2px solid var(--acento); }",
        "left-accent": ".cuerpo h2 { padding-left: 12px; border-left: 4px solid var(--acento); }",
        "numbered": (".cuerpo { counter-reset: seccion; } .cuerpo h2 { counter-increment: seccion; }"
                     ".cuerpo h2::before { content: counter(seccion, decimal-leading-zero); font: 600 0.6em var(--f-codigo);"
                     " color: #fff; background: var(--acento); border-radius: 6px; padding: 3px 8px; margin-right: 10px;"
                     " vertical-align: middle; }"),
    }
    reglas.append(h2[t["h2_style"]])
    parrafo = {
        "standard": "",
        "dropcap": (".cuerpo > p:first-of-type::first-letter { float: left; font: 700 3.2em/0.85 var(--f-titulo);"
                    " padding: 6px 10px 0 0; color: var(--acento); }"),
        "lead": (".cuerpo > p:first-of-type { font-size: 1.12em; color: var(--texto); background: var(--superficie);"
                 " border-left: 3px solid var(--acento); padding: 14px 18px; border-radius: var(--radio); }"),
    }
    reglas.append(parrafo[t["paragraph_style"]])
    aviso = {
        "left-bar": ".aviso { border-left: 4px solid var(--acento); background: var(--superficie); }",
        "outlined": ".aviso { border: 1.5px solid var(--acento); background: var(--fondo); }",
        "soft-tint": ".aviso { border: 1px solid var(--acento-suave); background: var(--acento-suave); }",
        "banner": (".aviso { border: 1px solid var(--acento); background: var(--acento-suave); }"
                   ".aviso strong { display: block; margin: -14px -18px 10px; padding: 8px 18px; background: var(--acento);"
                   " color: #fff; border-radius: var(--radio) var(--radio) 0 0; }"),
    }
    reglas.append(aviso[t["callout_style"]])
    lista = {
        "disc": "",
        "accent-dot": ".cuerpo ul li::marker { color: var(--acento); }",
        "check": (".cuerpo ul { list-style: none; padding-left: 6px; } .cuerpo ul li { position: relative; padding-left: 24px; }"
                  ".cuerpo ul li::before { content: ''; position: absolute; left: 3px; top: 0.5em; width: 10px; height: 5px;"
                  " border-left: 2px solid var(--acento); border-bottom: 2px solid var(--acento); transform: rotate(-45deg); }"),
        "steps": (".cuerpo ul, .cuerpo ol { list-style: none; padding-left: 0; counter-reset: paso; }"
                  ".cuerpo ul li, .cuerpo ol li { counter-increment: paso; position: relative; padding-left: 38px; margin: 0.6em 0; }"
                  ".cuerpo ul li::before, .cuerpo ol li::before { content: counter(paso); position: absolute; left: 0; top: 0.1em;"
                  " width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center;"
                  " font: 600 0.75em var(--f-codigo); color: var(--acento); background: var(--acento-suave); }"),
    }
    reglas.append(lista[t["list_style"]])
    cita = {
        "left-border": "blockquote { border-left: 4px solid var(--acento); padding: 4px 18px; }",
        "editorial-mark": ("blockquote { position: relative; padding: 8px 0 8px 48px; font: italic 1.2em/1.5 var(--f-titulo);"
                           " color: var(--texto); } blockquote::before { content: '“'; position: absolute; left: 0; top: -0.15em;"
                           " font: 700 3.4em/1 var(--f-titulo); color: var(--acento); }"),
        "centered-serif": ("blockquote { text-align: center; font: italic 1.15em/1.6 var(--f-titulo); padding: 18px 24px;"
                           " border-top: 1px solid var(--borde); border-bottom: 1px solid var(--borde); }"),
        "card": ("blockquote { background: var(--superficie); border: 1px solid var(--borde); border-radius: var(--radio);"
                 " padding: 16px 20px; }"),
    }
    reglas.append(cita[t["quote_style"]])
    imagen = {
        "clean": "",
        "bordered": "figure img { border: 1px solid var(--borde); padding: 6px; background: var(--superficie); }",
        "elevated": "figure img { box-shadow: 0 14px 32px rgba(15, 23, 42, 0.16); }",
        "rounded": "figure img { border-radius: 22px; border: 1px solid var(--borde); }",
    }
    reglas.append(imagen[t["image_frame"]])
    separador = {
        "solid": "hr { border: 0; border-top: 1px solid var(--borde); }",
        "dashed": "hr { border: 0; border-top: 2px dashed var(--acento); opacity: 0.6; }",
        "dots": ("hr { border: 0; text-align: center; overflow: visible; } hr::after { content: '• • •';"
                 " letter-spacing: 10px; color: var(--acento); font-weight: 700; }"),
        "fade": "hr { border: 0; height: 2px; background: linear-gradient(90deg, transparent, var(--acento), transparent); }",
    }
    reglas.append(separador[t["divider_style"]])
    if not t["code_bar"]:
        reglas.append(".codigo-barra { display: none; }")
    return "\n".join(r for r in reglas if r)


def _css_cabecera(t: dict) -> str:
    cabecera = {
        "minimal": ".entrada-cabecera { border-bottom: 1px solid var(--borde); padding-bottom: 18px; }",
        "centered": (".entrada-cabecera, .portada { text-align: center; } .entrada-meta { justify-content: center; }"
                     ".entrada-cabecera { border-bottom: 1px solid var(--borde); padding-bottom: 22px; }"
                     ".barra .contenedor { flex-direction: column; justify-content: center; padding: 16px 20px; }"),
        "banner": (".entrada-cabecera, .portada { background: var(--acento-suave); border: 1px solid var(--borde);"
                   " border-radius: var(--radio); padding: 26px 28px; } .portada { margin-top: 32px; }"),
        "split": (".entrada-cabecera, .portada { background: var(--superficie); border: 1px solid var(--borde);"
                  " border-radius: var(--radio); padding: 30px 32px; } .portada { margin-top: 32px; }"
                  ".entrada-cabecera h1, .portada h1 { font-size: 2.6rem; }"),
    }
    return cabecera[t["header"]]


def css(layout: dict | None) -> str:
    t = normalizar(layout)
    claro, oscuro = _variables(t, "claro"), _variables(t, "oscuro")
    fondo_codigo, barra_codigo, borde_codigo = SUPERFICIES_CODIGO[t["code_surface"]]
    sintaxis = HtmlFormatter(style=t["code_theme"]).get_style_defs(".resaltado")
    return f"""@import url('{url_fuentes(t)}');
/* Tema generado por el CMS de manu.dev a partir de la plantilla */
:root {{ {claro}
  --f-titulo:{FUENTES[t['font_heading']][1]};--f-texto:{FUENTES[t['font_body']][1]};
  --f-codigo:{FUENTES_CODIGO[t['font_code']][1]};--ancho:{t['width']}px;--radio:{t['radius']}px;
  --espacio:{ESPACIADOS[t['density']]};--codigo-fondo:{fondo_codigo};--codigo-barra:{barra_codigo};
  --codigo-borde:{borde_codigo}; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-tema="claro"]) {{ {oscuro} }} }}
:root[data-tema="oscuro"] {{ {oscuro} }}
:root[data-tema="claro"] {{ {claro} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--fondo); color: var(--texto); font: {t['font_size']}px/{t['line_height']} var(--f-texto); }}
a {{ color: inherit; text-decoration-color: var(--acento); text-underline-offset: 3px; }}
a:hover {{ color: var(--acento); }}
h1, h2, h3 {{ font-family: var(--f-titulo); letter-spacing: -0.02em; line-height: 1.2; color: var(--texto); }}
.contenedor {{ max-width: var(--ancho); margin: 0 auto; padding: 0 20px; }}
.barra {{ border-bottom: 1px solid var(--borde); }}
.barra .contenedor {{ display: flex; align-items: center; justify-content: space-between; min-height: 60px; gap: 12px; }}
.marca {{ font: 700 1.02rem var(--f-titulo); text-decoration: none; }}
.marca span {{ color: var(--acento); }}
.tema {{ font: 12px var(--f-codigo); background: none; border: 1px solid var(--borde); color: var(--suave);
  border-radius: 999px; padding: 4px 12px; cursor: pointer; }}
.portada {{ padding: 52px 0 22px; }}
.portada h1 {{ font-size: 2.2rem; margin: 0 0 8px; }}
.portada p {{ color: var(--suave); margin: 0; }}
.meta {{ font: 0.8em var(--f-codigo); color: var(--suave); }}
.etiqueta {{ font: 0.78em var(--f-codigo); color: var(--acento); margin-right: 8px; }}
.insignia {{ font: 700 0.72em var(--f-texto); color: var(--acento); background: var(--acento-suave);
  border-radius: 999px; padding: 3px 11px; letter-spacing: 0.01em; }}
.lista {{ list-style: none; padding: 0; margin: 28px 0 64px; }}
.lista h2 {{ font-size: 1.3rem; margin: 6px 0; }}
.lista h2 a {{ text-decoration: none; }}
.lista p {{ color: var(--suave); margin: 4px 0 0; }}
.lista-list li {{ border-top: 1px solid var(--borde); padding: 22px 0; }}
.lista-cards, .lista-magazine {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 18px; }}
.lista-cards li, .lista-magazine li {{ background: var(--fondo); border: 1px solid var(--borde);
  border-radius: var(--radio); overflow: hidden; }}
.tarjeta-texto {{ padding: 16px 18px 20px; }}
.lista-magazine li:first-child {{ grid-column: 1 / -1; display: grid; grid-template-columns: 1.3fr 1fr; }}
.lista-magazine li:first-child h2 {{ font-size: 1.8rem; }}
.lista-magazine li:first-child .tarjeta-texto {{ padding: 28px; align-self: center; }}
.portadilla {{ display: block; aspect-ratio: 16 / 9; width: 100%; object-fit: cover;
  background: linear-gradient(135deg, var(--acento-suave), var(--superficie)); }}
.lista-magazine li:first-child .portadilla {{ height: 100%; aspect-ratio: auto; min-height: 220px; }}
article {{ padding: 40px 0 72px; }}
.volver {{ display: inline-block; margin-bottom: 18px; }}
.entrada-cabecera {{ margin-bottom: 28px; }}
.entrada-meta {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
.entrada-cabecera h1 {{ font-size: 2.3rem; margin: 0 0 10px; }}
.entrada-cabecera .resumen {{ color: var(--suave); margin: 0 0 10px; font-size: 1.05em; }}
.indice {{ background: var(--superficie); border: 1px solid var(--borde); border-radius: var(--radio);
  padding: 14px 18px; margin: 0 0 28px; font-size: 0.9em; }}
.indice strong {{ color: var(--acento); font-family: var(--f-titulo); }}
.indice ol {{ margin: 6px 0 0; padding-left: 20px; }}
.cuerpo > * {{ margin-top: 0; margin-bottom: var(--espacio); }}
.cuerpo h2 {{ font-size: 1.45rem; margin-top: calc(var(--espacio) * 2); }}
.cuerpo h3 {{ font-size: 1.15rem; margin-top: calc(var(--espacio) * 1.5); }}
figure {{ margin-left: 0; margin-right: 0; }}
figure img {{ max-width: 100%; border-radius: var(--radio); display: block; margin: 0 auto; }}
figcaption {{ font-size: 0.85em; color: var(--suave); text-align: center; margin-top: 8px; }}
blockquote {{ margin-left: 0; margin-right: 0; color: var(--suave); }}
blockquote p {{ margin: 0; }}
blockquote cite {{ display: block; margin-top: 8px; font: normal 0.8em var(--f-texto); color: var(--suave); }}
.aviso {{ padding: 14px 18px; border-radius: var(--radio); }}
.aviso strong {{ color: var(--acento); font-family: var(--f-titulo); }}
.aviso p {{ margin: 4px 0 0; }}
.codigo {{ border: 1px solid var(--codigo-borde); border-radius: var(--radio); overflow: hidden; background: var(--codigo-fondo); }}
.codigo-barra {{ display: flex; justify-content: space-between; align-items: center; padding: 7px 14px;
  background: var(--codigo-barra); border-bottom: 1px solid var(--codigo-borde); font: 600 0.72em var(--f-codigo);
  color: var(--acento); text-transform: uppercase; letter-spacing: 0.04em; }}
.resaltado pre {{ margin: 0; padding: 16px; overflow-x: auto; font: 0.86em/1.6 var(--f-codigo); }}
{sintaxis}
.resaltado {{ background: var(--codigo-fondo) !important; }}
{_css_cabecera(t)}
{_css_bloques(t)}
footer {{ border-top: 1px solid var(--borde); padding: 28px 0; font: 0.8em var(--f-codigo); color: var(--suave); }}
footer a {{ margin-right: 14px; }}
@media (max-width: 640px) {{
  .lista-magazine li:first-child {{ grid-template-columns: 1fr; }}
  .entrada-cabecera h1, .portada h1 {{ font-size: 1.8rem; }}
}}
"""
