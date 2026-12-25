
"""
Tema visual compartilhado pelos geradores de cartões SVG.

Centraliza cores, fontes e funções auxiliares.
"""

from html import escape


# ==========================================
# 1. PALETA DE CORES
# ==========================================

COLORS = {
    "background": "#010409",
    "panel": "#0D1117",
    "panel_secondary": "#151B23",
    "border": "#3FB950",

    "petroleum": "#010409",
    "teal": "#3FB950",
    "turquoise_dark": "#010409",
    "turquoise": "#1F6FEB",
    "turquoise_light": "#4493F8",

    "text": "#F0F6FC",
    "muted": "#9198A1",

    "violet": {
        "accent": "#A78BF0",
        "shine": "#BD93F9",
        "deep": "#6B46C1",
        "mid": "#8B5CF6",
    },
    "cyan": {
        "accent": "#22D3EE",
        "shine": "#38BDF8",
        "deep": "#0891B2",
        "mid": "#06B6D4",
    },
    "blue": {
        "accent": "#3B82F6",
        "shine": "#60A5FA",
        "deep": "#1D4ED8",
        "mid": "#93C5FD",
    },
    "petroleum": {
        "accent": "#0F172A",
        "shine": "#1E293B",
        "deep": "#020617",
        "mid": "#1E293B",
    },
    "pink": {
        "accent": "#EC4899",
        "shine": "#F472B6",
        "deep": "#DB2777",
        "mid": "#F87171",
    },
    "lime": {
        "accent": "#A3E635",
        "shine": "#BBF7D0",
        "deep": "#65D300",
        "mid": "#84CC16",
    },
    "coral": {
        "accent": "#F87171",
        "shine": "#FEA5A5",
        "deep": "#EF4444",
        "mid": "#F87171",
    },
    "indigo": {
        "accent": "#6366F1",
        "shine": "#818CF8",
        "deep": "#4F46E5",
        "mid": "#A5F3FC",
    },
    "amber": {
        "accent": "#F59E0B",
        "shine": "#FBBF24",
        "deep": "#D97706",
        "mid": "#FBBF24",
    },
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


def get_palette(name):
    """Retorna uma paleta de cores pelo nome."""
    palettes = COLORS.get(name)
    if palettes and isinstance(palettes, dict):
        return palettes
    return COLORS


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
