
from pathlib import Path
import sys
import html

# ============================================================
# 1. CAMINHO DO PROJETO
# Permite executar este arquivo diretamente pelo PowerShell.
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.theme import get_palette, create_svg


# ============================================================
# 2. CONFIGURAÇÕES DO CARD
# ============================================================

WIDTH = 430
HEIGHT = 230

PALETTE = get_palette("violet")

OUTPUT = PROJECT_ROOT / "profile" / "card-01-nlp.svg"

# Cores principais da paleta
ACCENT = PALETTE["accent"]
SHINE = PALETTE["shine"]
DEEP = PALETTE["deep"]
MID = PALETTE["mid"]

# Cor semântica do indicador de repositório público
STATUS_COLOR = "#4ade80"

FONT_MONO = (
    "'JetBrains Mono','Cascadia Code',Consolas,"
    "'SF Mono',Menlo,monospace"
)

FONT_SANS = (
    "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
)


# ============================================================
# 3. FUNÇÕES AUXILIARES
# ============================================================

def svg_text(
    x,
    y,
    value,
    size,
    color,
    family,
    weight=400,
    anchor="start",
    letter_spacing=None,
):
    """Monta um elemento de texto SVG."""

    spacing = ""

    if letter_spacing is not None:
        spacing = f' letter-spacing="{letter_spacing}"'

    return (
        f'<text x="{x}" y="{y}" '
        f'font-family="{family}" '
        f'font-size="{size}" '
        f'font-weight="{weight}" '
        f'fill="{color}" '
        f'text-anchor="{anchor}"'
        f'{spacing}>'
        f'{html.escape(value)}'
        f'</text>'
    )


def create_chip(x, width, label):
    """Cria uma cápsula de tecnologia na parte inferior."""

    center = x + width / 2

    return f"""
    <rect
        x="{x}" y="186"
        width="{width}" height="24"
        rx="12"
        fill="{ACCENT}"
        fill-opacity=".12"
        stroke="{ACCENT}"
        stroke-opacity=".45"
    />

    {svg_text(
        center, 202.5, label,
        11, ACCENT, FONT_MONO,
        weight=600,
        anchor="middle"
    )}
    """


# ============================================================
# 4. CONSTRUÇÃO DO CARD NLP
# ============================================================

def build_card():

    elements = []

    # --------------------------------------------------------
    # 4.1. Fundo e borda
    # --------------------------------------------------------

    elements.append(f"""
    <rect
        x=".5" y=".5"
        width="429" height="229"
        rx="12"
        fill="#151B23"
        stroke="#3FB950"
    />
    """)

    # --------------------------------------------------------
    # 4.2. Gradiente radial de iluminação
    # --------------------------------------------------------

    elements.append(f"""
    <defs>

        <linearGradient
            id="nlp-shine-gradient"
            x1="0" y1="0"
            x2="1" y2="0"
        >
            <stop
                offset="0"
                stop-color="{SHINE}"
                stop-opacity="0"
            />

            <stop
                offset=".5"
                stop-color="{SHINE}"
            />

            <stop
                offset="1"
                stop-color="{SHINE}"
                stop-opacity="0"
            />
        </linearGradient>

        <radialGradient
            id="nlp-glow"
            cx="1" cy="0" r=".9"
        >
            <stop
                offset="0"
                stop-color="{ACCENT}"
                stop-opacity=".16"
            />

            <stop
                offset="1"
                stop-color="{ACCENT}"
                stop-opacity="0"
            />
        </radialGradient>

        <clipPath id="nlp-clip">
            <rect
                width="430"
                height="230"
                rx="12"
            />
        </clipPath>

    </defs>
    """)

    # --------------------------------------------------------
    # 4.3. Aplicação da iluminação radial
    # --------------------------------------------------------

    elements.append("""
    <rect
        width="430"
        height="230"
        rx="12"
        fill="url(#nlp-glow)"
    />
    """)

    # --------------------------------------------------------
    # 4.4. Brilho animado na borda superior
    # Mantém os valores e a duração do SVG de referência.
    # --------------------------------------------------------

    elements.append("""
    <g clip-path="url(#nlp-clip)">

        <rect
            x="-160"
            y="0"
            width="160"
            height="3"
            fill="url(#nlp-shine-gradient)"
        >
            <animate
                attributeName="x"
                values="-160;430;430"
                keyTimes="0;.6;1"
                dur="4s"
                repeatCount="indefinite"
            />
        </rect>

    </g>
    """)

    # --------------------------------------------------------
    # 4.5. Categoria
    # --------------------------------------------------------

    elements.append(
        svg_text(
            24, 36,
            "NATURAL LANGUAGE PROCESSING",
            11, ACCENT, FONT_MONO,
            weight=700,
            letter_spacing=2.5,
        )
    )

    # --------------------------------------------------------
    # 4.6. Título
    # --------------------------------------------------------

    elements.append(
        svg_text(
            24, 70,
            "NLP",
            25, "#F0F6FC", FONT_SANS,
            weight=800,
        )
    )

    # --------------------------------------------------------
    # 4.7. Indicador de repositório público
    # --------------------------------------------------------

    elements.append(f"""
    <rect
        x="329.6"
        y="20"
        width="76.4"
        height="22"
        rx="11"
        fill="{STATUS_COLOR}"
        fill-opacity=".12"
        stroke="{STATUS_COLOR}"
        stroke-opacity=".5"
    />

    <circle
        cx="341.6"
        cy="31"
        r="3.5"
        fill="{STATUS_COLOR}"
    >
        <animate
            attributeName="opacity"
            values="1;.3;1"
            dur="1.6s"
            repeatCount="indefinite"
        />
    </circle>
    """)

    elements.append(
        svg_text(
            373.8, 35,
            "PÚBLICO",
            10.5, STATUS_COLOR, FONT_MONO,
            weight=700,
            anchor="middle",
            letter_spacing=1,
        )
    )

    # --------------------------------------------------------
    # 4.8. Descrição
    # Texto dividido em três linhas, como no modelo.
    # --------------------------------------------------------

    description_lines = [
        "Projeto de estudo em",
        "processamento de linguagem",
        "natural.",
    ]

    description_y = [100, 122, 144]

    for line, y in zip(description_lines, description_y):

        elements.append(
            svg_text(
                24, y,
                line,
                14.5, "#9198A1", FONT_SANS,
                weight=400,
            )
        )

    # --------------------------------------------------------
    # 4.9. Tecnologias e identificadores
    # --------------------------------------------------------

    elements.append(create_chip(24, 54, "NLP"))
    elements.append(create_chip(85, 74, "JUPYTER"))
    elements.append(create_chip(166, 82, "NOTEBOOK"))

    # --------------------------------------------------------
    # 4.10. Montagem final do SVG
    # --------------------------------------------------------

    body = "\n".join(elements)

    return create_svg(
        WIDTH,
        HEIGHT,
        body,
        title=(
            "NLP - Projeto de estudo em "
            "processamento de linguagem natural"
        ),
    )


# ============================================================
# 5. GERAÇÃO DO ARQUIVO
# ============================================================

if __name__ == "__main__":

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    svg_content = build_card()

    OUTPUT.write_text(
        svg_content,
        encoding="utf-8",
    )

    print("Card NLP gerado com sucesso!")
    print(f"Arquivo: {OUTPUT}")
