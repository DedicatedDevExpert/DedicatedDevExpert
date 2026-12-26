"""Acrescenta ao github-stats.svg a animação Coletar > Transformar > Analisar > Visualizar.

Uso: python scripts_cards/gerar_github_stats.py [caminho_do_svg]
Só insere elementos novos. Rodar mais de uma vez não duplica a animação.
"""
import sys
from pathlib import Path

PADRAO = Path(__file__).resolve().parent.parent / "profile" / "github-stats.svg"
MARCA = "<!-- animacao-etapas -->"
DURACAO = "4s"
BOTOES = (30, 263, 496, 729)  # posição x de cada botão
# intervalos do ciclo em que o ponto está dentro de cada botão
JANELAS = ((0, 0.091), (0.209, 0.391), (0.509, 0.691), (0.809, 1))


def ponto():
    """Ponto de luz que passa por trás dos botões."""
    partes = []
    for raio, opacidade in ((9, 0.3), (4, 1)):
        partes.append(
            f'<circle cx="100.5" cy="103" r="{raio}" fill="#3FB950" opacity="{opacidade}">'
            f'<animate attributeName="cx" values="100.5;799.5;799.5" keyTimes="0;0.9;1" '
            f'dur="{DURACAO}" repeatCount="indefinite" /></circle>')
    return "".join(partes)


def destaques():
    """Borda verde que acende no botão onde o ponto está."""
    partes = []
    for x, (inicio, fim) in zip(BOTOES, JANELAS):
        passos = [(0, 0)] if inicio else []
        passos.append((inicio, 1))
        if fim < 1:
            passos.append((fim, 0))
        valores = ";".join(str(v) for _, v in passos)
        tempos = ";".join(str(t) for t, _ in passos)
        partes.append(
            f'<rect x="{x}" y="87" width="141" height="32" rx="16" fill="none" stroke="#3FB950" '
            f'stroke-width="2.5" opacity="0"><animate attributeName="opacity" values="{valores}" '
            f'keyTimes="{tempos}" calcMode="discrete" dur="{DURACAO}" repeatCount="indefinite" /></rect>')
    return "".join(partes)


def animar(svg):
    if MARCA in svg:
        return svg
    antes = '<rect x="30" y="87"'           # início do primeiro botão
    depois = '<g class="in" style="animation-delay:0.00s"><text'  # primeiro número
    if antes not in svg or depois not in svg:
        raise SystemExit("O layout do SVG mudou: não encontrei os botões.")
    svg = svg.replace(antes, MARCA + ponto() + antes, 1)
    return svg.replace(depois, destaques() + depois, 1)


if __name__ == "__main__":
    arquivo = Path(sys.argv[1]) if len(sys.argv) > 1 else PADRAO
    original = arquivo.read_bytes().decode("utf-8")
    arquivo.write_bytes(animar(original).encode("utf-8"))
    print("Atualizado:", arquivo)
