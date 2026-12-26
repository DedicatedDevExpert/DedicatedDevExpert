
from pathlib import Path
import sys

# ==========================================================
# CAMINHO RAIZ DO PROJETO
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.theme import get_palette, create_svg


# ==========================================================
# CONFIGURAÇÕES DO CARD
# ==========================================================

WIDTH = 430
HEIGHT = 230

PALETTE = get_palette("lime")

OUTPUT = PROJECT_ROOT / "profile" / "card-10-ollama-deepseek.svg"


# ==========================================================
# CONSTRUÇÃO DOS CHIPS
# ==========================================================

def create_chip(x, width, label):

    center = x + width / 2

    return f"""
    <rect x="{x}" y="186"
          width="{width}" height="24"
          rx="12"
          fill="{PALETTE['accent']}"
          fill-opacity=".12"
          stroke="{PALETTE['accent']}"
          stroke-opacity=".45"/>

    <text x="{center}" y="202.5"
          font-family="'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"
          font-size="11"
          font-weight="600"
          fill="{PALETTE['accent']}"
          text-anchor="middle">{label}</text>
    """


# ==========================================================
# CONSTRUÇÃO DO CARD
# ==========================================================

def build_card():

    elements = []

    # ------------------------------------------------------
    # GRADIENTES E RECORTE
    # ------------------------------------------------------

    elements.append(f"""
    <defs>

        <linearGradient id="ollama-shine-gradient"
                        x1="0" x2="1">

            <stop offset="0"
                  stop-color="{PALETTE['shine']}"
                  stop-opacity="0"/>

            <stop offset=".5"
                  stop-color="{PALETTE['shine']}"/>

            <stop offset="1"
                  stop-color="{PALETTE['shine']}"
                  stop-opacity="0"/>

        </linearGradient>

        <clipPath id="ollama-clip">
            <rect width="430" height="230" rx="12"/>
        </clipPath>

        <radialGradient id="ollama-glow"
                        cx="1" cy="0" r=".9">

            <stop offset="0"
                  stop-color="{PALETTE['accent']}"
                  stop-opacity=".16"/>

            <stop offset="1"
                  stop-color="{PALETTE['accent']}"
                  stop-opacity="0"/>

        </radialGradient>

    </defs>
    """)

    # ------------------------------------------------------
    # FUNDO E BORDA
    # ------------------------------------------------------

    elements.append(f"""
    <rect x=".5" y=".5"
          width="429" height="229"
          rx="12"
          fill="{PALETTE['deep']}"
          stroke="{PALETTE['border_start']}"/>

    <rect width="430" height="230"
          rx="12"
          fill="url(#ollama-glow)"/>
    """)

    # ------------------------------------------------------
    # ANIMAÇÃO DO BRILHO SUPERIOR
    # ------------------------------------------------------

    elements.append("""
    <g clip-path="url(#ollama-clip)">

        <rect x="-160" y="0"
              width="160" height="3"
              fill="url(#ollama-shine-gradient)">

            <animate attributeName="x"
                     values="-160;430;430"
                     keyTimes="0;.6;1"
                     dur="4s"
                     repeatCount="indefinite"/>

        </rect>

    </g>
    """)

    # ------------------------------------------------------
    # CATEGORIA
    # ------------------------------------------------------

    elements.append(f"""
    <text x="24" y="36"
          font-family="'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"
          font-size="11"
          font-weight="700"
          fill="{PALETTE['accent']}"
          text-anchor="start"
          letter-spacing="2.5">
        LOCAL AI · LARGE LANGUAGE MODELS
    </text>
    """)

    # ------------------------------------------------------
    # TÍTULO
    # ------------------------------------------------------

    elements.append("""
    <text x="24" y="70"
          font-family="'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
          font-size="25"
          font-weight="800"
          fill="#e6e7ee"
          text-anchor="start">
        Ollama DeepSeek-R1
    </text>
    """)

    # ------------------------------------------------------
    # INDICADOR DE STATUS
    # ------------------------------------------------------

    elements.append("""
    <rect x="329.6" y="20"
          width="76.4" height="22"
          rx="11"
          fill="#4ade80"
          fill-opacity=".12"
          stroke="#4ade80"
          stroke-opacity=".5"/>

    <circle cx="341.6" cy="31"
            r="3.5"
            fill="#4ade80">

        <animate attributeName="opacity"
                 values="1;.3;1"
                 dur="1.6s"
                 repeatCount="indefinite"/>

    </circle>

    <text x="373.8" y="35"
          font-family="'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"
          font-size="10.5"
          font-weight="700"
          fill="#4ade80"
          text-anchor="middle"
          letter-spacing="1">
        GITHUB
    </text>
    """)

    # ------------------------------------------------------
    # DESCRIÇÃO
    # ------------------------------------------------------

    elements.append("""
    <text x="24" y="100"
          font-family="'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
          font-size="14.5"
          font-weight="400"
          fill="#b9bccb"
          text-anchor="start">
        Guia para executar modelos de linguagem
    </text>

    <text x="24" y="122"
          font-family="'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
          font-size="14.5"
          font-weight="400"
          fill="#b9bccb"
          text-anchor="start">
        localmente com Ollama e integrar Python
    </text>

    <text x="24" y="144"
          font-family="'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
          font-size="14.5"
          font-weight="400"
          fill="#b9bccb"
          text-anchor="start">
        e automações com n8n.
    </text>
    """)

    # ------------------------------------------------------
    # IDENTIFICAÇÃO DO PROJETO
    # ------------------------------------------------------

    elements.append(create_chip(24, 75, "OLLAMA"))
    elements.append(create_chip(106, 105, "DEEPSEEK-R1"))
    elements.append(create_chip(218, 65, "LOCAL AI"))

    # ------------------------------------------------------
    # GERAÇÃO DO SVG
    # ------------------------------------------------------

    return create_svg(
        WIDTH,
        HEIGHT,
        "\n".join(elements),
        title="Ollama DeepSeek-R1 - Execução local de modelos de linguagem"
    )


# ==========================================================
# EXECUÇÃO
# ==========================================================

if __name__ == "__main__":

    svg = build_card()

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"Card gerado com sucesso: {OUTPUT}")
