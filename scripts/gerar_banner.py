"""Gera o banner animado e os botões do perfil. Uso: python gerar_perfil.py
Edite as constantes abaixo e rode de novo. Sem dependências externas
(com fonttools + Poppins-Bold.ttf na pasta, o nome vira vetor)."""
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = "DedicatedDevExpert"
NOME = "Marcos Roberto"
SUBTITULO = "PYTHON · VISÃO COMPUTACIONAL · NLP"
TAGS = "OPENCV · NUMPY · NLTK · SCIKIT-LEARN · RICH"
FRASES = [
    "contando dados com OpenCV",
    "separando fake news com NLP",
    "modelando um carrinho com POO",
    "colorindo o terminal com Rich",
]
MONO = "ui-monospace,SFMono-Regular,Consolas,'DejaVu Sans Mono',Menlo,monospace"
SAIDA = Path("assets")


def texto(x, y, s, tam, cor, esp=0.0, extra=""):
    """Texto monoespaçado com largura travada, igual em qualquer sistema."""
    larg = len(s) * (tam * 0.6 + esp)
    return (f'<text xml:space="preserve" x="{x}" y="{y}" font-size="{tam}" fill="{cor}" '
            f'textLength="{larg:.1f}" lengthAdjust="spacing" {extra}>{escape(s)}</text>')


def nome_grande(x, y, tam=74):
    fonte = next((p for p in (Path("Poppins-Bold.ttf"),
                  Path("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf")) if p.exists()), None)
    try:
        from fontTools.ttLib import TTFont
        from fontTools.pens.svgPathPen import SVGPathPen
        f = TTFont(fonte)
        glifos, cmap, k = f.getGlyphSet(), f.getBestCmap(), tam / f["head"].unitsPerEm
        partes, avanco = [], 0
        for ch in NOME:
            g = glifos[cmap[ord(ch)]]
            pen = SVGPathPen(glifos)
            g.draw(pen)
            partes.append(f'<path transform="translate({avanco} 0)" d="{pen.getCommands()}"/>')
            avanco += g.width - 12
        esc = min(k, 560 / avanco)
        # gradiente nas coordenadas da fonte, para atravessar o nome inteiro
        grad = (f'<linearGradient id="nome" gradientUnits="userSpaceOnUse" x1="0" x2="{avanco}">'
                '<stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#ffd43b"/>'
                '<stop offset="1" stop-color="#4ea8ff"/></linearGradient>')
        # cada letra recebe o gradiente deslocado pela própria posição
        defs, letras, pos = [], [], 0
        for i, (ch, p) in enumerate(zip(NOME, partes)):
            defs.append(grad.replace('id="nome"', f'id="n{i}"').replace(
                f'x1="0" x2="{avanco}"', f'x1="{-pos}" x2="{avanco - pos}"'))
            letras.append(p.replace("<path ", f'<path fill="url(#n{i})" '))
            pos += glifos[cmap[ord(ch)]].width - 12
        return (f'<defs>{"".join(defs)}</defs><g aria-label="{NOME}" '
                f'transform="translate({x} {y}) scale({esc:.5f} {-esc:.5f})">{"".join(letras)}</g>')
    except Exception:
        return (f'<text x="{x}" y="{y}" font-family="Poppins,Segoe UI,Arial,sans-serif" '
                f'font-weight="800" font-size="{tam}" fill="#ffd43b" textLength="540" '
                f'lengthAdjust="spacingAndGlyphs">{NOME}</text>')


def digitacao(x, y, tam=18):
    """Digita, pausa e apaga cada frase, em loop (SMIL, funciona no GitHub)."""
    cw, quadro = tam * 0.6, []          # quadro = (tempo, frase, nº de letras)
    t = 0.0
    for i, f in enumerate(FRASES):
        for n in range(len(f) + 1):
            quadro.append((t, i, n)); t += 0.065
        t += 1.8
        for n in range(len(f) - 1, -1, -1):
            quadro.append((t, i, n)); t += 0.03
        t += 0.25
    tempos = ";".join(f"{q[0] / t:.5f}" for q in quadro)

    def anim(attr, valores):
        return (f'<animate attributeName="{attr}" values="{";".join(valores)}" keyTimes="{tempos}" '
                f'dur="{t:.2f}s" calcMode="discrete" repeatCount="indefinite"/>')
    s = ""
    for i, f in enumerate(FRASES):
        larg = [f"{(n * cw) if j == i else 0:.1f}" for _, j, n in quadro]
        ini = len(f) * cw if i == 0 else 0
        s += (f'<clipPath id="c{i}"><rect x="{x}" y="{y - 20}" height="28" width="{ini:.1f}">'
              f'{anim("width", larg)}</rect></clipPath>'
              f'<g clip-path="url(#c{i})">{texto(x, y, f, tam, "#eef4ff")}</g>')
    pos = [f"{x + n * cw + 2:.1f}" for _, _, n in quadro]
    s += (f'<rect class="pisca" x="{x + len(FRASES[0]) * cw + 2}" y="{y - 15}" width="9" height="19" '
          f'fill="#ffd43b">{anim("x", pos)}</rect>')
    return s


def codigo(x, y):
    K, V, P, T = "#4ea8ff", "#7ee2a8", "#7f8ba3", "#eef4ff"
    linhas = [
        [("marcos", T), (" = {", P)],
        [('  "github"', K), (": ", P), (f'"{USUARIO}"', V), (",", P)],
        [('  "estudo"', K), (": ", P), ('"UNINTER"', V), (",", P)],
        [('  "base"', K), (":   ", P), ('"Python + POO"', V), (",", P)],
        [('  "visao"', K), (":  [", P), ('"OpenCV"', V), (", ", P), ('"NumPy"', V), ("],", P)],
        [('  "nlp"', K), (":    [", P), ('"NLTK"', V), (", ", P), ('"sklearn"', V), ("],", P)],
        [("}", P)],
    ]
    s = ""
    for n, linha in enumerate(linhas):
        yy, xx = y + n * 24, x + 34
        s += texto(x, yy, str(n + 1), 12, "#3d4861")
        for pedaco, cor in linha:
            s += texto(round(xx, 1), yy, pedaco, 13.5, cor)
            xx += len(pedaco) * 8.1
    return s


FACES = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)],
         4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
         5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
         6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def dados(x, y, valores=(5, 3, 6)):
    """Simula a saída do contador: cada dado ganha sua caixa de detecção."""
    s = ""
    for i, v in enumerate(valores):
        cx = x + i * 66
        pontos = "".join(f'<circle cx="{cx + a * 9}" cy="{y + b * 9}" r="3.3" fill="#0b1020"/>'
                         for a, b in FACES[v])
        s += (f'<rect x="{cx - 18}" y="{y - 18}" width="36" height="36" rx="7" fill="#eef4ff"/>{pontos}'
              f'<g class="det" style="animation-delay:{i * .6}s">'
              f'<rect x="{cx - 24}" y="{y - 24}" width="48" height="48" fill="none" stroke="#7ee2a8" stroke-width="2"/>'
              f'<rect x="{cx + 14}" y="{y - 32}" width="16" height="15" fill="#7ee2a8"/>'
              f'{texto(cx + 18, y - 21, str(v), 12, "#06130d", extra="font-weight=" + chr(34) + "700" + chr(34))}</g>')
    soma = f"soma = {sum(valores)}"
    s += f'<g class="det" style="animation-delay:{len(valores) * .6}s">{texto(x + 208, y + 5, soma, 17, "#ffd43b")}</g>'
    return s


def banner():
    W, H = 1200, 420
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{MONO}" role="img" aria-label="{NOME}: {SUBTITULO}">
<style>
.pisca{{animation:p 1s steps(1) infinite}} @keyframes p{{50%{{opacity:0}}}}
.det{{animation:d 6s ease-out infinite both}} @keyframes d{{0%,8%{{opacity:0}}14%,90%{{opacity:1}}100%{{opacity:0}}}}
.brilho{{animation:b 9s ease-in-out infinite alternate}} @keyframes b{{to{{transform:translate(60px,20px)}}}}
@media (prefers-reduced-motion:reduce){{.pisca,.det,.brilho{{animation:none}}}}
</style>
<defs>
<radialGradient id="g1"><stop stop-color="#1f5fa8" stop-opacity=".55"/><stop offset="1" stop-color="#1f5fa8" stop-opacity="0"/></radialGradient>
<radialGradient id="g2"><stop stop-color="#b8860b" stop-opacity=".28"/><stop offset="1" stop-color="#b8860b" stop-opacity="0"/></radialGradient>
<pattern id="pts" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#fff" opacity=".07"/></pattern>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#090e1a"/>
<ellipse class="brilho" cx="150" cy="20" rx="520" ry="300" fill="url(#g1)"/>
<ellipse class="brilho" cx="1080" cy="430" rx="460" ry="260" fill="url(#g2)"/>
<rect width="{W}" height="{H}" fill="url(#pts)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#232d45"/>
<circle class="pisca" cx="62" cy="80" r="5" fill="#7ee2a8"/>
{texto(76, 85, f"~/{USUARIO} · online · Brasil", 14, "#8b97b0")}
{nome_grande(56, 175)}
<rect x="60" y="200" width="120" height="4" rx="2" fill="#ffd43b"/><rect x="187" y="200" width="36" height="4" rx="2" fill="#4ea8ff"/>
{texto(60, 242, SUBTITULO, 15, "#8cc4ff", 2.5, 'font-weight="700"')}
{texto(60, 295, "›", 24, "#7ee2a8", extra='font-weight="700"')}
{digitacao(86, 293)}
{texto(60, 345, TAGS, 12, "#7f8ba3", 1.6)}
<rect x="690" y="32" width="470" height="356" rx="12" fill="#0f1526" stroke="#232d45"/>
<circle cx="712" cy="52" r="6" fill="#ff5f57"/><circle cx="732" cy="52" r="6" fill="#febc2e"/><circle cx="752" cy="52" r="6" fill="#28c840"/>
{texto(890, 57, "marcos.py", 13, "#8b97b0")}
<path d="M690 72H1160M690 266H1160" stroke="#232d45"/>
{codigo(712, 101)}
{texto(712, 290, "$ python contagem_dados.py", 12.5, "#8b97b0")}
{dados(742, 340)}
</svg>'''


def botao(rotulo, fundo, cor):
    larg = int(len(rotulo) * 10.4 + 48)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="44" font-family="{MONO}">'
            f'<rect width="{larg}" height="44" rx="8" fill="{fundo}"/>'
            f'{texto(24, 27, rotulo, 14, cor, 2, "font-weight=" + chr(34) + "700" + chr(34))}</svg>')


BOTOES = [  # arquivo, rótulo, repositório, fundo, cor
    ("repos", "REPOSITÓRIOS", "?tab=repositories", "#131a2c", "#eef4ff"),
    ("visao", "VISÃO COMPUTACIONAL", "visao_computacional_contagem_dados", "#ffd43b", "#10131c"),
    ("nlp", "PROJETO NLP", "NLP", "#131a2c", "#8cc4ff"),
]

if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "banner.svg").write_text(banner(), encoding="utf-8")
    links = []
    for arq, rotulo, destino, fundo, cor in BOTOES:
        (SAIDA / f"{arq}.svg").write_text(botao(rotulo, fundo, cor), encoding="utf-8")
        url = f"https://github.com/{USUARIO}" + (destino if destino.startswith("?") else f"/{destino}")
        links.append(f'  <a href="{url}"><img src="assets/{arq}.svg" alt="{rotulo}" height="40"></a>')
    Path("README.md").write_text(
        f'<p align="center">\n  <img src="assets/banner.svg" alt="{NOME} - {SUBTITULO}" width="100%">\n</p>\n\n'
        '<p align="center">\n' + "\n".join(links) + "\n</p>\n", encoding="utf-8")
    print("Pronto: README.md e assets/")
