
from pathlib import Path

from theme import COLORS, FONT_SANS, FONT_MONO, linear_gradient, svg_text, create_svg


WIDTH = 320
HEIGHT = 190

OUTPUT = Path(__file__).resolve().parent.parent / "profile" / "focus-card.svg"


def build_card():

    elements = []

    elements.append("""
    <rect width="320" height="190" rx="15"
          fill="url(#card-bg)"
          stroke="url(#card-border)" stroke-width="1.5"/>

    <rect x="1" y="1" width="318" height="4" rx="2"
          fill="url(#card-accent)"/>
    """)

    # Ícone de gráfico
    elements.append("""
    <circle cx="53" cy="67" r="27"
            fill="#123A43" stroke="#1F9BA1" stroke-width="1.5"/>

    <path d="M37 81 V55 M37 81 H70"
          stroke="#94A3B8" stroke-width="1.5"
          fill="none" opacity="0.7"/>

    <path d="M40 74 L48 65 L56 70 L67 53"
          stroke="#34C1C6" stroke-width="2.5"
          fill="none" stroke-linecap="round"
          stroke-linejoin="round"/>
    """)

    # Pulso do gráfico
    elements.append("""
    <circle cx="67" cy="53" r="4"
            fill="#34C1C6">
        <animate attributeName="r"
                 values="3;6;3"
                 dur="2s"
                 repeatCount="indefinite"/>
        <animate attributeName="opacity"
                 values="1;0.4;1"
                 dur="2s"
                 repeatCount="indefinite"/>
    </circle>
    """)

    # Título
    elements.append(svg_text(
        95, 48, "FOCO TÉCNICO",
        size=11, color="#72E6DE",
        weight=700, font=FONT_MONO
    ))

    elements.append(svg_text(
        95, 76, "Áreas de interesse",
        size=18, color=COLORS["text"],
        weight=700
    ))

    # Especialidades
    elements.append(svg_text(
        95, 99, "Machine Learning",
        size=12, color="#C4E6E9"
    ))

    elements.append(svg_text(
        95, 118, "Deep Learning",
        size=12, color="#C4E6E9"
    ))

    elements.append(svg_text(
        95, 137, "Visualização de dados",
        size=12, color="#C4E6E9"
    ))

    # Gráfico animado inferior
    elements.append("""
    <path
        d="M30 164 Q70 150 105 160 T175 150 T245 157 T290 143"
        fill="none"
        stroke="#34C1C6"
        stroke-width="2.5"
        stroke-linecap="round"
        stroke-dasharray="400"
        stroke-dashoffset="400">

        <animate
            attributeName="stroke-dashoffset"
            values="400;0;400"
            dur="5s"
            repeatCount="indefinite"/>
    </path>

    <circle cx="290" cy="143" r="3.5" fill="#34C1C6">
        <animate attributeName="opacity"
                 values="0.3;1;0.3"
                 dur="2s"
                 repeatCount="indefinite"/>
    </circle>
    """)

    return "\n".join(elements)


def generate():

    gradients = (
        linear_gradient("card-bg", "#0A2033", "#14504D")
        + linear_gradient("card-border", "#09627F", "#34C1C6")
        + linear_gradient("card-accent", "#09627F", "#72E6DE")
    )

    svg = create_svg(
        WIDTH,
        HEIGHT,
        build_card(),
        "Foco técnico",
        gradients
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"Card gerado: {OUTPUT}")


if __name__ == "__main__":
    generate()
