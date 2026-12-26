

"""
Gera o cabeçalho animado do perfil GitHub.

Arquivo de saída:
profile/header-python.svg

Elementos animados:
- Entrada progressiva das barras;
- Linha de tendência acompanhando as barras;
- Animação de desenho da linha;
- Destaque sutil nos pontos da linha.
"""

from pathlib import Path

from theme import (
    COLORS,
    FONT_SANS,
    FONT_MONO,
    linear_gradient,
    svg_text,
    create_svg,
)


# ==========================================================
# 1. CONFIGURAÇÕES
# ==========================================================

WIDTH = 1000
HEIGHT = 280

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "profile"
OUTPUT_FILE = OUTPUT_DIR / "header-python.svg"

NAME = "Marcos Oliveira"

SUBTITLE = (
    "CIÊNCIA DE DADOS  |  INTELIGÊNCIA ARTIFICIAL"
)

DESCRIPTION = (
    "Explorando dados, inteligência artificial "
    "e visualização de informações."
)


# ==========================================================
# 2. GRADIENTES
# ==========================================================

def build_gradients():

    return (
        linear_gradient(
            "main-gradient",
            COLORS["petroleum"],
            COLORS["turquoise_light"],
        )
        +
        linear_gradient(
            "panel-gradient",
            COLORS["panel"],
            COLORS["panel_secondary"],
        )
    )


# ==========================================================
# 3. PAINEL DE VISUALIZAÇÃO
# ==========================================================

def build_data_panel():

    elements = []

    # Fundo do painel
    elements.append("""
    <rect
        x="610"
        y="42"
        width="345"
        height="195"
        rx="16"
        fill="url(#panel-gradient)"
        stroke="#197473"
        stroke-width="1"
    />
    """)

    # Título do painel
    elements.append(
        svg_text(
            635,
            70,
            "DATA ANALYTICS",
            size=13,
            color=COLORS["turquoise_light"],
            weight=700,
            font=FONT_MONO,
        )
    )

    # Linhas de referência
    for y in [105, 145, 185]:

        elements.append(f"""
        <line
            x1="635"
            y1="{y}"
            x2="930"
            y2="{y}"
            stroke="#94A3B8"
            stroke-width="0.7"
            opacity="0.16"
        />
        """)

    # Alturas das barras
    bar_values = [45, 75, 58, 105, 85, 125, 95, 140]

    trend_points = []

    # ------------------------------------------------------
    # 3.1 BARRAS ANIMADAS
    # ------------------------------------------------------

    for index, bar_height in enumerate(bar_values):

        x = 650 + index * 34
        final_y = 205 - bar_height

        elements.append(f"""
        <rect
            x="{x}"
            y="{final_y}"
            width="17"
            height="{bar_height}"
            rx="4"
            fill="url(#main-gradient)"
            opacity="0.92"
        >
            <animate
                attributeName="height"
                values="0;{bar_height}"
                dur="1.2s"
                begin="{index * 0.12}s"
                fill="freeze"
            />

            <animate
                attributeName="y"
                values="205;{final_y}"
                dur="1.2s"
                begin="{index * 0.12}s"
                fill="freeze"
            />
        </rect>
        """)

        # Centro horizontal de cada barra
        point_x = x + 8.5

        # A linha fica 8 pixels acima do topo da barra
        point_y = final_y - 8

        trend_points.append((point_x, point_y))

    # ------------------------------------------------------
    # 3.2 LINHA DE TENDÊNCIA
    # ------------------------------------------------------

    points_string = " ".join(
        f"{x},{y}" for x, y in trend_points
    )

    # Comprimento aproximado para animação do traçado
    line_length = 400

    elements.append(f"""
    <polyline
        points="{points_string}"
        fill="none"
        stroke="#34C1C6"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-dasharray="{line_length}"
        stroke-dashoffset="{line_length}"
    >
    <animate
        attributeName="stroke-dashoffset"
        values="{line_length};0;{line_length}"
        dur="4s"
        begin="0s"
        repeatCount="indefinite"
    />
    </polyline>
    """)

    # ------------------------------------------------------
    # 3.3 PONTOS DA LINHA
    # ------------------------------------------------------

    for index, (x, y) in enumerate(trend_points):

        elements.append(f"""
        <circle
            cx="{x}"
            cy="{y}"
            r="3.5"
            fill="#34C1C6"
            opacity="0"
        >
            <animate
                attributeName="opacity"
                values="0;1"
                dur="0.3s"
                begin="{1.0 + index * 0.15}s"
                fill="freeze"
            />

            <animate
                attributeName="r"
                values="2.5;4;2.5"
                dur="2s"
                begin="{1.0 + index * 0.15}s"
                repeatCount="indefinite"
            />
        </circle>
        """)

    return "\n".join(elements)


# ==========================================================
# 4. CONSTRUÇÃO DO CABEÇALHO
# ==========================================================

def build_header():

    elements = []

    # Fundo principal
    elements.append(f"""
    <rect
        width="{WIDTH}"
        height="{HEIGHT}"
        rx="18"
        fill="{COLORS['background']}"
    />
    """)

    # Faixa superior em gradiente
    elements.append("""
    <rect
        x="0"
        y="0"
        width="1000"
        height="5"
        rx="2"
        fill="url(#main-gradient)"
    />
    """)

    # Identificação
    elements.append(
        svg_text(
            45,
            65,
            "PORTFOLIO  /  DATA & AI",
            size=12,
            color=COLORS["turquoise_light"],
            weight=600,
            font=FONT_MONO,
        )
    )

    # Nome
    elements.append(
        svg_text(
            45,
            125,
            NAME,
            size=36,
            color=COLORS["text"],
            weight=700,
            font=FONT_SANS,
        )
    )

    # Subtítulo
    elements.append(
        svg_text(
            45,
            163,
            SUBTITLE,
            size=14,
            color=COLORS["turquoise_light"],
            weight=600,
            font=FONT_MONO,
        )
    )

    # Descrição
    elements.append(
        svg_text(
            45,
            199,
            DESCRIPTION,
            size=13,
            color=COLORS["muted"],
            weight=400,
            font=FONT_SANS,
        )
    )

    # Linha decorativa
    elements.append("""
    <rect
        x="45"
        y="220"
        width="85"
        height="3"
        rx="1.5"
        fill="url(#main-gradient)"
    />
    """)

    # Painel de dados
    elements.append(build_data_panel())

    return "\n".join(elements)


# ==========================================================
# 5. GERAÇÃO DO ARQUIVO SVG
# ==========================================================

def generate_header():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    definitions = build_gradients()
    body = build_header()

    svg_content = create_svg(
        width=WIDTH,
        height=HEIGHT,
        body=body,
        title="Cabeçalho - Marcos Oliveira",
        definitions=definitions,
    )

    OUTPUT_FILE.write_text(
        svg_content,
        encoding="utf-8",
    )

    print("Cabeçalho gerado com sucesso!")
    print(f"Arquivo: {OUTPUT_FILE}")


# ==========================================================
# 6. EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    generate_header()


















"""
Gerador independente do cabeçalho do perfil GitHub.

Utiliza as configurações compartilhadas de theme.py
e gera o arquivo header-python.svg.
"""

# from pathlib import Path

# from scripts.theme import (
#     COLORS,
#     FONT_SANS,
#     FONT_MONO,
#     linear_gradient,
#     svg_text,
#     create_svg,
# )


# # ==========================================
# # 1. CAMINHOS DO PROJETO
# # ==========================================

# ROOT_DIR = Path(__file__).resolve().parent.parent

# PROFILE_DIR = ROOT_DIR / "profile"

# HEADER_OUTPUT = PROFILE_DIR / "header-python.svg"


# # ==========================================
# # 2. CONFIGURAÇÕES DO CABEÇALHO
# # ==========================================

# WIDTH = 1000
# HEIGHT = 280

# NAME = "Marcos Oliveira"

# SUBTITLE = "CIÊNCIA DE DADOS  |  INTELIGÊNCIA ARTIFICIAL"

# DESCRIPTION = (
#     "Explorando dados, inteligência artificial "
#     "e visualização de informações."
# )


# # ==========================================
# # 3. DEFINIÇÕES DOS GRADIENTES
# # ==========================================

# def build_gradients():
#     """Cria os gradientes utilizados no cabeçalho."""

#     main_gradient = linear_gradient(
#         "main-gradient",
#         COLORS["petroleum"],
#         COLORS["turquoise_light"],
#     )

#     panel_gradient = linear_gradient(
#         "panel-gradient",
#         COLORS["panel"],
#         COLORS["panel_secondary"],
#     )

#     return main_gradient + panel_gradient


# # ==========================================
# # 4. PAINEL DE VISUALIZAÇÃO DE DADOS
# # ==========================================

# def build_data_panel():
#     """Desenha um painel decorativo com gráficos."""

#     elements = []

#     # Fundo do painel
#     elements.append("""
#     <rect
#         x="610" y="42"
#         width="345" height="195"
#         rx="16"
#         fill="url(#panel-gradient)"
#         stroke="#197473"
#         stroke-opacity="0.55"
#     />
#     """)

#     # Título do painel
#     elements.append(
#         svg_text(
#             635, 70,
#             "DATA ANALYTICS",
#             size=12,
#             color=COLORS["turquoise_light"],
#             weight=700,
#             font=FONT_MONO,
#         )
#     )

#     # Linhas horizontais de referência
#     for y in [105, 145, 185]:
#         elements.append(f"""
#         <line
#             x1="635" y1="{y}"
#             x2="930" y2="{y}"
#             stroke="#94A3B8"
#             stroke-opacity="0.15"
#         />
#         """)

#     # Barras decorativas
#     bar_values = [45, 75, 58, 105, 85, 125, 95, 140]

#     for index, bar_height in enumerate(bar_values):

#         x = 650 + index * 34
#         y = 205 - bar_height

#         elements.append(f"""
#         <rect
#             x="{x}" y="{y}"
#             width="17"
#             height="{bar_height}"
#             rx="4"
#             fill="url(#main-gradient)"
#             opacity="0.9"
#         />
#         """)

#     # Linha decorativa de tendência
#     points = [
#         (650, 145),
#         (685, 132),
#         (720, 150),
#         (755, 115),
#         (790, 125),
#         (825, 92),
#         (860, 108),
#         (895, 80),
#     ]

#     points_string = " ".join(
#         f"{x},{y}" for x, y in points
#     )

#     elements.append(f"""
#     <polyline
#         points="{points_string}"
#         fill="none"
#         stroke="#34C1C6"
#         stroke-width="2.5"
#         stroke-linecap="round"
#         stroke-linejoin="round"
#     />
#     """)

#     # Pontos da linha
#     for x, y in points:

#         elements.append(f"""
#         <circle
#             cx="{x}" cy="{y}"
#             r="3.5"
#             fill="#34C1C6"
#         />
#         """)

#     return "".join(elements)


# # ==========================================
# # 5. CONSTRUÇÃO DO CABEÇALHO
# # ==========================================

# def build_header():
#     """Monta todos os elementos do cabeçalho."""

#     elements = []

#     # Fundo principal
#     elements.append(f"""
#     <rect
#         width="{WIDTH}"
#         height="{HEIGHT}"
#         rx="20"
#         fill="{COLORS['background']}"
#         stroke="{COLORS['border']}"
#         stroke-width="1.5"
#     />
#     """)

#     # Faixa superior em gradiente
#     elements.append("""
#     <rect
#         x="1" y="1"
#         width="998" height="5"
#         rx="3"
#         fill="url(#main-gradient)"
#     />
#     """)

#     # Identificação da área
#     elements.append(
#         svg_text(
#             48, 65,
#             "INTELIGÊNCIA • DADOS • TECNOLOGIA",
#             size=12,
#             color=COLORS["turquoise_light"],
#             weight=700,
#             font=FONT_MONO,
#         )
#     )

#     # Nome
#     elements.append(
#         svg_text(
#             45, 125,
#             NAME,
#             size=43,
#             color=COLORS["text"],
#             weight=700,
#         )
#     )

#     # Subtítulo
#     elements.append(
#         svg_text(
#             48, 160,
#             SUBTITLE,
#             size=13,
#             color=COLORS["turquoise"],
#             weight=700,
#             font=FONT_MONO,
#         )
#     )

#     # Descrição
#     elements.append(
#         svg_text(
#             48, 202,
#             DESCRIPTION,
#             size=15,
#             color=COLORS["muted"],
#         )
#     )

#     # Linha de destaque
#     elements.append("""
#     <rect
#         x="48" y="222"
#         width="105" height="4"
#         rx="2"
#         fill="url(#main-gradient)"
#     />
#     """)

#     # Painel de visualização de dados
#     elements.append(build_data_panel())

#     return "".join(elements)


# # ==========================================
# # 6. GERAÇÃO E SALVAMENTO DO SVG
# # ==========================================

# def generate_header():
#     """Gera e salva o cabeçalho SVG."""

#     PROFILE_DIR.mkdir(
#         parents=True,
#         exist_ok=True,
#     )

#     gradients = build_gradients()

#     body = build_header()

#     svg_content = create_svg(
#         width=WIDTH,
#         height=HEIGHT,
#         body=body,
#         title="Marcos Oliveira - Ciência de Dados e IA",
#         definitions=gradients,
#     )

#     HEADER_OUTPUT.write_text(
#         svg_content,
#         encoding="utf-8",
#     )

#     print(
#         f"Cabeçalho gerado com sucesso: {HEADER_OUTPUT}"
#     )


# # ==========================================
# # 7. EXECUÇÃO PRINCIPAL
# # ==========================================

# if __name__ == "__main__":
#     generate_header()
