
from pathlib import Path

from theme import COLORS, FONT_SANS, FONT_MONO, linear_gradient, svg_text, create_svg


WIDTH = 320
HEIGHT = 190

OUTPUT = Path(__file__).resolve().parent.parent / "profile" / "formation-card.svg"


def build_card():

    elements = []

    elements.append("""
    <rect width="320" height="190" rx="15"
          fill="url(#card-bg)"
          stroke="url(#card-border)" stroke-width="1.5"/>
    """)

    # Faixa superior
    elements.append("""
    <rect x="1" y="1" width="318" height="4" rx="2"
          fill="url(#card-accent)"/>
    """)

    # Ícone de formação
    elements.append("""
    <circle cx="53" cy="67" r="27"
            fill="#12333D" stroke="#1F9BA1" stroke-width="1.5"/>

    <path d="M34 63 L53 53 L72 63 L53 73 Z"
          fill="none" stroke="#34C1C6"
          stroke-width="2" stroke-linejoin="round"/>

    <path d="M41 67 V77 Q53 85 65 77 V67"
          fill="none" stroke="#34C1C6" stroke-width="2"/>

    <path d="M72 63 V76"
          stroke="#34C1C6" stroke-width="2"
          stroke-linecap="round"/>
    """)

    # Brilho pulsante no ícone
    elements.append("""
    <circle cx="53" cy="67" r="31"
            fill="none" stroke="#34C1C6"
            stroke-width="1" opacity="0">
        <animate attributeName="opacity"
                 values="0;0.5;0"
                 dur="3s"
                 repeatCount="indefinite"/>
        <animate attributeName="r"
                 values="27;34;27"
                 dur="3s"
                 repeatCount="indefinite"/>
    </circle>
    """)

    # Título
    elements.append(svg_text(
        95, 48, "FORMAÇÃO",
        size=11, color="#34C1C6",
        weight=700, font=FONT_MONO
    ))

    elements.append(svg_text(
        95, 77, "Ciência de Dados",
        size=19, color=COLORS["text"],
        weight=700
    ))

    # Status
    elements.append("""
    <rect x="95" y="91" width="92" height="23"
          rx="11.5" fill="#123D3B"
          stroke="#197473" stroke-width="1"/>
    """)

    elements.append(svg_text(
        108, 107, "CONCLUÍDO",
        size=10, color="#65D6C5",
        weight=700, font=FONT_MONO
    ))

    # Elementos gráficos: pontos de dados
    elements.append("""
    <g stroke="#34C1C6" stroke-width="1.5" fill="none">
        <path d="M35 145 L75 132 L115 151 L155 128 L195 143 L235 124 L275 139"
              opacity="0.55">
            <animate attributeName="stroke-dasharray"
                     values="0 400;400 0"
                     dur="5s"
                     repeatCount="indefinite"/>
        </path>
    </g>
    """)

    points = [
        (35, 145), (75, 132), (115, 151),
        (155, 128), (195, 143), (235, 124), (275, 139)
    ]

    for index, (x, y) in enumerate(points):

        elements.append(f"""
        <circle cx="{x}" cy="{y}" r="3.5"
                fill="#34C1C6">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="{index * 0.25}s"
                     repeatCount="indefinite"/>
        </circle>
        """)

    return "\n".join(elements)


def generate():

    gradients = (
        linear_gradient("card-bg", "#0A1B2B", "#123D4B")
        + linear_gradient("card-border", "#09627F", "#34C1C6")
        + linear_gradient("card-accent", "#09627F", "#34C1C6")
    )

    svg = create_svg(
        WIDTH,
        HEIGHT,
        build_card(),
        "Formação em Ciência de Dados",
        gradients
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"Card gerado: {OUTPUT}")


if __name__ == "__main__":
    generate()
