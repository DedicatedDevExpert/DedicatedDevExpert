
from pathlib import Path

from scripts.theme import COLORS, FONT_SANS, FONT_MONO, linear_gradient, svg_text, create_svg


WIDTH = 320
HEIGHT = 190

OUTPUT = Path(__file__).resolve().parent.parent / "profile" / "ai-card.svg"


def build_card():

    elements = []

    elements.append("""
    <rect width="320" height="190" rx="15"
          fill="url(#card-bg)"
          stroke="url(#card-border)" stroke-width="1.5"/>

    <rect x="1" y="1" width="318" height="4" rx="2"
          fill="url(#card-accent)"/>
    """)

    # Ícone de inteligência artificial
    elements.append("""
    <circle cx="53" cy="67" r="27"
            fill="#010409" stroke="#3FB950" stroke-width="1.5"/>

    <path d="M53 48 V86 M34 67 H72
             M40 54 L66 80 M66 54 L40 80"
          stroke="#4493F8" stroke-width="1.5"
          opacity="0.65"/>

    <circle cx="53" cy="67" r="8"
            fill="#151B23" stroke="#1F6FEB"
            stroke-width="2"/>
    """)

    # Circuitos com animação de brilho
    circuit_nodes = [
        (53, 48), (53, 86), (34, 67),
        (72, 67), (40, 54), (66, 80),
        (66, 54), (40, 80)
    ]

    for index, (x, y) in enumerate(circuit_nodes):

        elements.append(f"""
        <circle cx="{x}" cy="{y}" r="2.8"
                fill="#72E6DE">
            <animate attributeName="opacity"
                     values="0.25;1;0.25"
                     dur="2s"
                     begin="{index * 0.2}s"
                     repeatCount="indefinite"/>
        </circle>
        """)

    # Título
    elements.append(svg_text(
        95, 48, "PÓS-GRADUAÇÃO",
        size=11, color="#F0F6FC",
        weight=700, font=FONT_MONO
    ))

    elements.append(svg_text(
        95, 77, "Engenharia de IA",
        size=19, color=COLORS["text"],
        weight=700
    ))

    # Status
    elements.append("""
    <rect x="95" y="91" width="119" height="23"
          rx="11.5" fill="#151B23"
          stroke="#3FB950" stroke-width="1"/>
    """)

    elements.append(svg_text(
        107, 107, "EM ANDAMENTO",
        size=10, color="#F0F6FC",
        weight=700, font=FONT_MONO
    ))

    # Circuitos decorativos na parte inferior
    elements.append("""
    <g fill="none" stroke="#4493F8"
       stroke-width="1.5" stroke-linecap="round">

        <path d="M30 145 H85 V132 H125"
              opacity="0.7">
            <animate attributeName="opacity"
                     values="0.2;1;0.2"
                     dur="3s"
                     repeatCount="indefinite"/>
        </path>

        <path d="M125 132 H165 V151 H210"
              opacity="0.7">
            <animate attributeName="opacity"
                     values="1;0.2;1"
                     dur="3s"
                     repeatCount="indefinite"/>
        </path>

        <path d="M210 151 H250 V135 H290"
              opacity="0.7">
            <animate attributeName="opacity"
                     values="0.2;1;0.2"
                     dur="3s"
                     begin="1s"
                     repeatCount="indefinite"/>
        </path>
    </g>

    <g fill="#F0F6FC">
        <circle cx="125" cy="132" r="3"/>
        <circle cx="210" cy="151" r="3"/>
        <circle cx="250" cy="135" r="3"/>
    </g>
    """)

    return "\n".join(elements)


def generate():

    gradients = (
        linear_gradient("card-bg", "#0B2631", "#123D4B")
        + linear_gradient("card-border", "#3FB950", "#4493F8")
        + linear_gradient("card-accent", "#3FB950", "#F0F6FC")
    )

    svg = create_svg(
        WIDTH,
        HEIGHT,
        build_card(),
        "Pós-graduação em Engenharia de IA",
        gradients
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"Card gerado: {OUTPUT}")


if __name__ == "__main__":
    generate()
