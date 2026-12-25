
"""
Gerador independente do cartão Git Bash.

Gera terminal-card.svg com cursor piscando
através de animação SVG/SMIL.
"""

from pathlib import Path

from scripts.theme import (
    COLORS,
    FONT_MONO,
    svg_text,
    linear_gradient,
    create_svg,
)


# ==========================================
# 1. CAMINHOS DO PROJETO
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent

PROFILE_DIR = ROOT_DIR / "profile"

TERMINAL_OUTPUT = PROFILE_DIR / "terminal-card.svg"


# ==========================================
# 2. CONFIGURAÇÕES DO TERMINAL
# ==========================================

WIDTH = 1000
HEIGHT = 310

BACKGROUND = "#010409"
TERMINAL_PANEL = "#0D1117"
TITLE_BAR = "#151B23"

TEXT_COLOR = "#F0F6FC"
MUTED_COLOR = "#9198A1"
PROMPT_COLOR = "#3FB950"


# ==========================================
# 3. GRADIENTES
# ==========================================

def build_gradients():
    """Cria o gradiente da moldura."""

    return linear_gradient(
        "terminal-border",
        COLORS["petroleum"],
        COLORS["turquoise_light"],
    )


# ==========================================
# 4. BARRA SUPERIOR
# ==========================================

def build_terminal_header():
    """Desenha a barra superior da janela."""

    elements = []

    # Fundo da barra
    elements.append(f"""
    <rect
        x="2" y="2"
        width="{WIDTH - 4}" height="38"
        rx="12"
        fill="{TITLE_BAR}"
    />
    """)

    # Indicadores da janela
    window_buttons = [
        (25, "#FF5F57"),
        (43, "#FEBC2E"),
        (61, "#28C840"),
    ]

    for x, color in window_buttons:
        elements.append(f"""
        <circle
            cx="{x}" cy="21"
            r="5"
            fill="{color}"
        />
        """)

    # Título centralizado
    elements.append("""
    <text
        x="500" y="26"
        text-anchor="middle"
        fill="#9198A1"
        font-family="Consolas, monospace"
        font-size="12"
        font-weight="600"
    >MINGW64 — GIT BASH</text>
    """)

    # Identificação à direita
    elements.append(
        svg_text(
            925, 26,
            "TERMINAL",
            size=10,
            color=COLORS["turquoise_light"],
            weight=600,
            font=FONT_MONO,
        )
    )

    return "".join(elements)


# ==========================================
# 5. IDENTIFICAÇÃO DO PROMPT
# ==========================================

def build_prompt():
    """Desenha usuário, ambiente, diretório e branch."""

    elements = []

    elements.append(
        svg_text(
            30, 85,
            "marcos@data-lab",
            size=15,
            color=PROMPT_COLOR,
            weight=700,
            font=FONT_MONO,
        )
    )

    elements.append(
        svg_text(
            205, 85,
            "MINGW64",
            size=15,
            color="#3FB950",
            weight=700,
            font=FONT_MONO,
        )
    )

    elements.append(
        svg_text(
            295, 85,
            "~/projeto_meu_git",
            size=15,
            color=TEXT_COLOR,
            weight=600,
            font=FONT_MONO,
        )
    )

    elements.append(
        svg_text(
            490, 85,
            "(main)",
            size=15,
            color=PROMPT_COLOR,
            weight=700,
            font=FONT_MONO,
        )
    )

    return "".join(elements)


# ==========================================
# 6. COMANDOS E RESPOSTAS
# ==========================================

def build_terminal_content():
    """Desenha os comandos e suas respostas."""

    elements = []

    # Identificação do prompt
    elements.append(build_prompt())

    # Primeiro comando
    elements.append(
        svg_text(
            30, 125,
            "$",
            size=15,
            color=PROMPT_COLOR,
            weight=700,
            font=FONT_MONO,
        )
    )

    elements.append(
        svg_text(
            55, 125,
            "python --version",
            size=15,
            color=TEXT_COLOR,
            weight=600,
            font=FONT_MONO,
        )
    )

    # Resposta
    elements.append(
        svg_text(
            30, 153,
            "Python 3.12",
            size=14,
            color=MUTED_COLOR,
            font=FONT_MONO,
        )
    )

    # Segundo comando
    elements.append(
        svg_text(
            30, 193,
            "$",
            size=15,
            color=PROMPT_COLOR,
            weight=700,
            font=FONT_MONO,
        )
    )

    elements.append(
        svg_text(
            55, 193,
            "git branch --show-current",
            size=15,
            color=TEXT_COLOR,
            weight=600,
            font=FONT_MONO,
        )
    )

    # Resposta
    elements.append(
        svg_text(
            30, 221,
            "main",
            size=14,
            color=MUTED_COLOR,
            font=FONT_MONO,
        )
    )

    # Último prompt
    elements.append(
        svg_text(
            30, 270,
            "$",
            size=16,
            color=PROMPT_COLOR,
            weight=700,
            font=FONT_MONO,
        )
    )

    return "".join(elements)


# ==========================================
# 7. CURSOR ANIMADO
# ==========================================

def build_cursor():
    """
    Cria o cursor com animação de opacidade.

    O cursor alterna entre visível e invisível
    continuamente, a cada segundo.
    """

    return """
    <rect
        x="52"
        y="253"
        width="9"
        height="19"
        rx="1"
        fill="#3FB950"
    >
        <animate
            attributeName="opacity"
            values="1;0;1"
            keyTimes="0;0.5;1"
            calcMode="discrete"
            dur="1s"
            repeatCount="indefinite"
        />
    </rect>
    """


# ==========================================
# 8. CONSTRUÇÃO DO TERMINAL
# ==========================================

def build_terminal():
    """Monta a janela completa do Git Bash."""

    elements = []

    # Fundo externo
    elements.append(f"""
    <rect
        x="1" y="1"
        width="{WIDTH - 2}"
        height="{HEIGHT - 2}"
        rx="14"
        fill="{BACKGROUND}"
        stroke="url(#terminal-border)"
        stroke-width="2"
    />
    """)

    # Painel interno
    elements.append(f"""
    <rect
        x="3" y="39"
        width="{WIDTH - 6}"
        height="{HEIGHT - 42}"
        rx="10"
        fill="{TERMINAL_PANEL}"
    />
    """)

    # Barra superior
    elements.append(build_terminal_header())

    # Divisória
    elements.append("""
    <line
        x1="3" y1="41"
        x2="997" y2="41"
        stroke="#197473"
        stroke-opacity="0.45"
    />
    """)

    # Comandos e respostas
    elements.append(build_terminal_content())

    # Cursor piscando
    elements.append(build_cursor())

    return "".join(elements)


# ==========================================
# 9. GERAÇÃO E SALVAMENTO
# ==========================================

def generate_terminal():
    """Gera e salva o cartão SVG."""

    PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    gradients = build_gradients()

    body = build_terminal()

    svg_content = create_svg(
        width=WIDTH,
        height=HEIGHT,
        body=body,
        title="Git Bash - Terminal de Marcos Oliveira",
        definitions=gradients,
    )

    TERMINAL_OUTPUT.write_text(
        svg_content,
        encoding="utf-8",
    )

    print(
        f"Terminal gerado com sucesso: {TERMINAL_OUTPUT}"
    )


# ==========================================
# 10. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":
    generate_terminal()
