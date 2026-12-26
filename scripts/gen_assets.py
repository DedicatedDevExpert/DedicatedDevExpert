
"""
Gerador de cartões SVG do perfil GitHub.

HEADER_OUTPUT = PROFILE_DIR / "header-python.svg"
"""

from pathlib import Path

from scripts.theme import (
    COLORS,
    FONT_SANS,
    FONT_MONO,
    linear_gradient,
    svg_text,
    create_svg,
)


# ==========================================
# 1. CAMINHOS DO PROJETO
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent

PROFILE_DIR = ROOT_DIR / "profile"

HEADER_OUTPUT = PROFILE_DIR / "header.svg"


# ==========================================
# 2. CONFIGURAÇÕES DO CABEÇALHO
# ==========================================

WIDTH = 1000
HEIGHT = 280

NAME = "Marcos Oliveira"

SUBTITLE = "CIÊNCIA DE DADOS  |  INTELIGÊNCIA ARTIFICIAL"

DESCRIPTION = (
    "Explorando dados, inteligência artificial "
    "e visualização de informações."
)


# ==========================================
# 3. DEFINIÇÕES DOS GRADIENTES
# ==========================================

def build_gradients():
    """Cria os gradientes utilizados no cabeçalho."""

    main_gradient = linear_gradient(
        "main-gradient",
        COLORS["petroleum"],
        COLORS["turquoise_light"],
    )

    panel_gradient = linear_gradient(
        "panel-gradient",
        COLORS["panel"],
        COLORS["panel_secondary"],
    )

    return main_gradient + panel_gradient


# ==========================================
# 4. PAINEL DE VISUALIZAÇÃO DE DADOS
# ==========================================

def build_data_panel():
    """Desenha um painel decorativo com gráficos."""

    elements = []

    # Fundo do painel
    elements.append("""
    <rect
        x="610" y="42"
        width="345" height="195"
        rx="16"
        fill="url(#panel-gradient)"
        stroke="#3FB950"
        stroke-opacity="0.55"
    />
    """)

    # Título do painel
    elements.append(
        svg_text(
            635, 70,
            "DATA ANALYTICS",
            size=12,
            color=COLORS["turquoise_light"],
            weight=700,
            font=FONT_MONO,
        )
    )

    # Linha horizontal de referência
    for y in [105, 145, 185]:
        elements.append(f"""
        <line
            x1="635" y1="{y}"
            x2="930" y2="{y}"
            stroke="#9198A1"
            stroke-opacity="0.15"
        />
        """)

    # Barras decorativas
    bar_values = [45, 75, 58, 105, 85, 125, 95, 140]

    for index, bar_height in enumerate(bar_values):
        x = 650 + index * 34
        y = 205 - bar_height

        elements.append(f"""
        <rect
            x="{x}" y="{y}"
            width="17"
            height="{bar_height}"
            rx="4"
            fill="url(#main-gradient)"
            opacity="0.9"
        />
        """)

    # Linha decorativa de tendência
    elements.append("""
    <polyline
        points="
            650,145
            685,132
            720,150
            755,115
            790,125
            825,92
            860,108
            895,80
        "
        fill="none"
        stroke="#4493F8"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-linejoin="round"
    />
    """)

    # Pontos da linha
    for x, y in [
        (650, 145),
        (685, 132),
        (720, 150),
        (755, 115),
        (790, 125),
        (825, 92),
        (860, 108),
        (895, 80),
    ]:
        elements.append(f"""
        <circle
            cx="{x}" cy="{y}"
            r="3.5"
            fill="#4493F8"
        />
        """)

    return "".join(elements)


# ==========================================
# 5. CONSTRUÇÃO DO CABEÇALHO
# ==========================================

def build_header():
    """Monta todos os elementos visuais do cabeçalho."""

    elements = []

    # Fundo principal
    elements.append(f"""
    <rect
        width="{WIDTH}"
        height="{HEIGHT}"
        rx="20"
        fill="{COLORS['background']}"
        stroke="{COLORS['border']}"
        stroke-width="1.5"
    />
    """)

    # Faixa superior em gradiente
    elements.append("""
    <rect
        x="1" y="1"
        width="998" height="5"
        rx="3"
        fill="url(#main-gradient)"
    />
    """)

    # Identificação da área
    elements.append(
        svg_text(
            48, 65,
            "INTELIGÊNCIA • DADOS • TECNOLOGIA",
            size=12,
            color=COLORS["turquoise_light"],
            weight=700,
            font=FONT_MONO,
        )
    )

    # Nome
    elements.append(
        svg_text(
            45, 125,
            NAME,
            size=43,
            color=COLORS["text"],
            weight=700,
        )
    )

    # Subtítulo
    elements.append(
        svg_text(
            48, 160,
            SUBTITLE,
            size=13,
            color=COLORS["turquoise"],
            weight=700,
            font=FONT_MONO,
        )
    )

    # Descrição
    elements.append(
        svg_text(
            48, 202,
            DESCRIPTION,
            size=15,
            color=COLORS["muted"],
        )
    )

    # Linha de destaque
    elements.append("""
    <rect
        x="48" y="222"
        width="105" height="4"
        rx="2"
        fill="url(#main-gradient)"
    />
    """)

    # Painel de dados
    elements.append(build_data_panel())

    return "".join(elements)


# ==========================================
# 6. GERAÇÃO E SALVAMENTO DO SVG
# ==========================================

def generate_header():
    """Gera e salva o arquivo header.svg."""

    PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    gradients = build_gradients()

    body = build_header()

    svg_content = create_svg(
        width=WIDTH,
        height=HEIGHT,
        body=body,
        title="Marcos Oliveira - Ciência de Dados e IA",
        definitions=gradients,
    )

    HEADER_OUTPUT.write_text(
        svg_content,
        encoding="utf-8",
    )

    print(f"Header gerado com sucesso: {HEADER_OUTPUT}")


# ==========================================
# 7. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":
    generate_header()
