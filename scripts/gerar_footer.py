"""Gera profile/footer.svg. Uso: python scripts_cards/gerar_footer.py"""
from pathlib import Path

LARGURA, ALTURA = 850, 100
DESTINO = Path(__file__).resolve().parent.parent / "profile" / "footer.svg"


def onda(y0, y1, y2, y3):
    """Caminho fechado de uma onda a partir de quatro alturas."""
    return (f"M0 {y0} C140 {y0 - 10} 250 {y1} 420 {y1} "
            f"S700 {y2} {LARGURA} {y3} V{ALTURA} H0 Z")


def camada(quadros, opacidade, duracao):
    # repete o primeiro quadro no fim para o laço não dar salto
    formas = [onda(*q) for q in quadros + quadros[:1]]
    curvas = ";".join(["0.45 0 0.55 1"] * len(quadros))
    tempos = ";".join(f"{i / len(quadros):g}" for i in range(len(quadros) + 1))
    return f"""  <path d="{formas[0]}" fill="url(#degrade)" opacity="{opacidade}">
    <animate attributeName="d" dur="{duracao}s" repeatCount="indefinite"
             calcMode="spline" keyTimes="{tempos}" keySplines="{curvas}"
             values="{';'.join(formas)}"/>
  </path>"""


def gerar():
    fundo = camada([(52, 40, 66, 38), (48, 62, 40, 56), (60, 50, 50, 44)], 0.45, 9)
    frente = camada([(70, 74, 68, 66), (66, 56, 82, 70), (74, 80, 58, 76)], 0.85, 7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {ALTURA}" role="img" aria-label="build passed, obrigado pela visita">
  <defs>
    <linearGradient id="degrade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#44237c"/>
      <stop offset="0.5" stop-color="#2e447c"/>
      <stop offset="1" stop-color="#14707c"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font: 11px Consolas, 'Courier New', monospace; fill: #6e7681; }}
    .forte {{ fill: #1f2328; font-weight: 700; }}
    @media (prefers-color-scheme: dark) {{ .forte {{ fill: #e6edf3; }} }}
  </style>
  <text x="307" y="18" textLength="78"><tspan fill="#3fb950">✓</tspan> build passed</text>
  <text x="393" y="18">·</text>
  <text class="forte" x="408" y="18" textLength="130">obrigado pela visita</text>
  <rect x="543" y="8" width="4" height="13" fill="#a371f7">
    <animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" repeatCount="indefinite"/>
  </rect>
{fundo}
{frente}
</svg>
"""


DESTINO.parent.mkdir(exist_ok=True)
DESTINO.write_text(gerar(), encoding="utf-8")
print("Gerado:", DESTINO)
