#!/usr/bin/env python3
"""Gera um SVG animado no estilo do Git Bash (mintty). Uso: python gerar_terminal.py [saida.svg]"""
import sys
from xml.sax.saxutils import escape

# ----- Conteúdo (edite aqui) -----
USUARIO = "marcos@data-lab"
PASTA = "~/projeto_meu_git"
BRANCH = "main"
TITULO = "MINGW64:/c/Users/marcos/projeto_meu_git"
COMANDOS = [  # (comando, [linhas de saída])
    ("python --version", ["Python 3.12"]),
    ("git branch --show-current", ["main"]),
]

# ----- Aparência -----
LARGURA = 1000
FONTE = "'Lucida Console', Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"
TAM, CW, LH = 15, 9, 21          # fonte, largura da célula, altura da linha
X0, Y0, BARRA = 14, 58, 34       # margem, 1ª linha de base, barra de título
FUNDO, TEXTO = "#000000", "#D0D0D0"
VERDE, MAGENTA, AMARELO, CIANO = "#3AE23A", "#D75FD7", "#D7D700", "#00D7D7"

# ----- Tempos da animação (segundos) -----
INICIO, TECLA, ENTER, PAUSA, FINAL = 0.8, 0.08, 0.35, 0.9, 4.0


def texto(col, y, conteudo, cor, extra="", filho=""):
    """Texto em grade: cada caractere tem seu x, alinhando com qualquer fonte."""
    xs = " ".join(str(X0 + (col + i) * CW) for i in range(len(conteudo)))
    return f'<text x="{xs}" y="{y}" fill="{cor}"{extra} xml:space="preserve">{escape(conteudo)}{filho}</text>'


def montar_linha_do_tempo():
    """Devolve itens (instante, svg_sem_animação), posições do cursor, nº de linhas e duração."""
    itens, cursor = [], []
    t, linha = INICIO, 0
    y = lambda n: Y0 + n * LH

    def prompt(instante):
        nonlocal linha
        col = 0
        for parte, cor in ((USUARIO, VERDE), ("MINGW64", MAGENTA),
                           (PASTA, AMARELO), (f"({BRANCH})", CIANO)):
            itens.append((instante, (col, y(linha), parte, cor)))
            col += len(parte) + 1
        linha += 1
        itens.append((instante, (0, y(linha), "$", TEXTO)))
        cursor.append((instante, 2, linha))

    prompt(0)
    for comando, saidas in COMANDOS:
        for i, letra in enumerate(comando):
            t += TECLA
            if letra != " ":
                itens.append((t, (2 + i, y(linha), letra, TEXTO)))
            cursor.append((t, 3 + i, linha))
        t += ENTER
        linha += 1
        cursor.append((t, 0, linha))
        for saida in saidas:
            itens.append((t, (0, y(linha), saida, TEXTO)))
            linha += 1
        linha += 1                      # linha em branco antes do próximo prompt
        prompt(t)
        t += PAUSA
    return itens, cursor, linha + 1, t + FINAL


def gerar():
    itens, cursor, linhas, dur = montar_linha_do_tempo()
    altura = Y0 + (linhas - 1) * LH + 20

    def anim(atributo, pares):
        valores = ";".join(str(v) for _, v in pares)
        tempos = ";".join(f"{i / dur:.4f}" for i, _ in pares)
        return (f'<animate attributeName="{atributo}" values="{valores}" keyTimes="{tempos}" '
                f'calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/>')

    corpo = []
    for instante, args in itens:
        # sem atributo opacity: onde não há animação, o terminal aparece completo
        filho = anim("opacity", [(0, 0), (instante, 1)]) if instante else ""
        corpo.append(texto(*args, filho=filho))

    xs = [(i, X0 + c * CW) for i, c, _ in cursor]
    ys = [(i, Y0 + l * LH - 13) for i, _, l in cursor]
    corpo.append(
        f'<rect x="{xs[-1][1]}" y="{ys[-1][1]}" width="{CW}" height="17" fill="{TEXTO}">'
        f'{anim("x", xs)}{anim("y", ys)}'
        '<animate attributeName="fill-opacity" values="1;0" keyTimes="0;0.5" '
        'calcMode="discrete" dur="1s" repeatCount="indefinite"/></rect>')

    meio, w = BARRA / 2, LARGURA
    botoes = (
        f'<g stroke="#E6E6E6" stroke-width="1" fill="none">'
        f'<path d="M{w-119} {meio}h10"/>'
        f'<rect x="{w-73}" y="{meio-5}" width="10" height="10"/>'
        f'<path d="M{w-27} {meio-5}l10 10m0-10l-10 10"/></g>')
    icone = (
        f'<rect x="10" y="{meio-8}" width="16" height="16" rx="2" fill="#000" stroke="#888"/>'
        f'<path d="M13 {meio-4}l4 3-4 3" fill="none" stroke="{VERDE}" stroke-width="1.5"/>'
        f'<path d="M18 {meio+4}h5" stroke="#E6E6E6" stroke-width="1.5"/>')

    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{altura}" '
        f'viewBox="0 0 {w} {altura}" role="img">',
        '<title>Git Bash - Terminal de Marcos Oliveira</title>',
        f'<clipPath id="janela"><rect width="{w}" height="{altura}" rx="8"/></clipPath>',
        '<g clip-path="url(#janela)">',
        f'<rect width="{w}" height="{altura}" fill="{FUNDO}"/>',
        f'<rect width="{w}" height="{BARRA}" fill="#202020"/>',
        icone,
        f'<text x="34" y="{meio+4}" fill="#E6E6E6" font-family="\'Segoe UI\', Arial, sans-serif" '
        f'font-size="12">{escape(TITULO)}</text>',
        botoes,
        f'<g font-family="{escape(FONTE)}" font-size="{TAM}">',
        *corpo,
        '</g></g>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{altura-1}" rx="8" fill="none" stroke="#3A3A3A"/>',
        '</svg>', ''])


if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else "terminal-card.svg"
    with open(destino, "w", encoding="utf-8") as arquivo:
        arquivo.write(gerar())
    print(f"SVG gerado: {destino}")
