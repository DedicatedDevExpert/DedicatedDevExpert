
"""
Tema visual compartilhado pelos geradores de cartões SVG.

Centraliza cores, fontes e funções auxiliares.
"""

from html import escape


# ==========================================
# 1. PALETA DE CORES
# ==========================================

COLORS = {
    "background": "#0A0F1A",
    "panel": "#0D1725",
    "panel_secondary": "#12333D",
    "border": "#197473",

    "petroleum": "#09627F",
    "teal": "#197473",
    "turquoise_dark": "#0F8999",
    "turquoise": "#1F9BA1",
    "turquoise_light": "#34C1C6",

    "text": "#E2E8F0",
    "muted": "#94A3B8",
}


# ==========================================
# 2. FONTES
# ==========================================

FONT_SANS = (
    "'Segoe UI', Inter, Roboto, "
    "Arial, sans-serif"
)

FONT_MONO = (
    "'JetBrains Mono', Consolas, "
    "monospace"
)


# ==========================================
# 3. GRADIENTES
# ==========================================

def linear_gradient(
    gradient_id,
    start_color,
    end_color,
    direction="0%"
):
    """Cria uma definição de gradiente linear."""

    return f"""
    <linearGradient
        id="{escape(gradient_id)}"
        x1="0%" y1="0%"
        x2="100%" y2="{direction}"
    >
        <stop offset="0%" stop-color="{start_color}"/>
        <stop offset="100%" stop-color="{end_color}"/>
    </linearGradient>
    """


# ==========================================
# 4. FUNÇÃO PARA CRIAR TEXTOS SVG
# ==========================================

def svg_text(
    x,
    y,
    content,
    size=16,
    color=None,
    weight=400,
    font=None,
):
    """Gera um elemento de texto SVG."""

    color = color or COLORS["text"]
    font = font or FONT_SANS

    return f"""
    <text
        x="{x}"
        y="{y}"
        fill="{color}"
        font-family="{font}"
        font-size="{size}"
        font-weight="{weight}"
    >{escape(str(content))}</text>
    """


# ==========================================
# 5. DOCUMENTO SVG
# ==========================================

def create_svg(width, height, body, title, definitions=""):
    """Monta o documento SVG completo."""

    return f"""
    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="{width}"
        height="{height}"
        viewBox="0 0 {width} {height}"
        role="img"
    >
        <title>{escape(title)}</title>

        <defs>
            {definitions}
        </defs>

        {body}

    </svg>
    """
