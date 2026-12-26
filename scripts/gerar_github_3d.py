#!/usr/bin/env python3
"""Gera github-activity-3d.svg com as contribuições dos últimos 12 meses.

Uso: python gerar_github_3d.py [usuario]
Só usa a biblioteca padrão (Python 3.9+). Requer GH_TOKEN (ambiente ou .env).
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = "DedicatedDevExpert"
SAIDA = Path(__file__).with_name("github-activity-3d.svg")

# Geometria da grade isométrica
ORIGEM = (112, 213)          # canto de trás, à esquerda
SEMANA = (16.3, 2.64)        # deslocamento por semana
DIA = (-10.0, 8.57)          # deslocamento por dia da semana
ALTURA_MAX = 112
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()
# (topo, frente, lateral) por nível de atividade
CORES = [
    ("#151B23", "#10151c", "#0D1117"),
    ("#1a4a96", "#153a75", "#112e5c"),  # tom escurecido do #1F6FEB
    ("#1F6FEB", "#1854b0", "#134290"),
    ("#4493F8", "#326cb6", "#285691"),
    ("#A5CBFA", "#7794b8", "#5c7493"),  # mistura de #4493F8 com #F0F6FC
]
CICLO = 10  # segundos entre uma onda e outra


def hoje() -> date:
    """Data atual no horário de Brasília (o GitHub Actions roda em UTC)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    except Exception:  # Windows sem o pacote tzdata
        return datetime.now(timezone(timedelta(hours=-3))).date()


def ler_token() -> str:
    """Variável de ambiente (GitHub Actions) ou arquivo .env (teste local)."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    env = Path(__file__).with_name(".env")
    if not token and env.exists():
        for linha in env.read_text(encoding="utf-8-sig").splitlines():
            chave, _, valor = linha.partition("=")
            if chave.strip() in ("GH_TOKEN", "GITHUB_TOKEN"):
                token = valor.strip().strip("\"'")
    if not token:
        sys.exit("Token não encontrado. Crie um arquivo .env com a linha GH_TOKEN=seu_token")
    return token


CONSULTA = """
query($usuario: String!, $de: DateTime!, $ate: DateTime!) {
  user(login: $usuario) {
    contributionsCollection(from: $de, to: $ate) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""
NIVEIS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def buscar(usuario: str, inicio: date, fim: date) -> dict:
    """Retorna {data: (quantidade, nivel)} usando a API GraphQL do GitHub."""
    token = ler_token()
    dias = {}
    # A API aceita no máximo 1 ano por consulta, então consulta ano a ano
    for ano in range(inicio.year, fim.year + 1):
        de, ate = max(inicio, date(ano, 1, 1)), min(fim, date(ano, 12, 31))
        corpo = json.dumps({"query": CONSULTA, "variables": {
            "usuario": usuario, "de": f"{de}T00:00:00Z", "ate": f"{ate}T23:59:59Z"}})
        req = urllib.request.Request(
            "https://api.github.com/graphql", data=corpo.encode(),
            headers={"Authorization": f"Bearer {token}", "User-Agent": "gerar-github-3d"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resposta:
                r = json.load(resposta)
        except urllib.error.HTTPError as erro:
            sys.exit(f"GitHub respondeu {erro.code}. Confira se o token é válido.")
        if r.get("errors") or not r.get("data", {}).get("user"):
            sys.exit(f"Erro na consulta: {r.get('errors') or 'usuário não encontrado'}")
        calendario = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        for semana in calendario["weeks"]:
            for item in semana["contributionDays"]:
                dia = date.fromisoformat(item["date"])
                if inicio <= dia <= fim:
                    dias[dia] = (item["contributionCount"], NIVEIS[item["contributionLevel"]])
    esperado = (fim - inicio).days + 1
    if len(dias) != esperado:
        raise RuntimeError(f"Dados incompletos ({len(dias)}/{esperado} dias); SVG não alterado.")
    return dias


def ponto(semana: float, dia: float, altura: float = 0):
    return (ORIGEM[0] + semana * SEMANA[0] + dia * DIA[0],
            ORIGEM[1] + semana * SEMANA[1] + dia * DIA[1] - altura)


def poligono(pontos, cor, borda="none"):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pontos)
    return f'<polygon points="{p}" fill="{cor}" stroke="{borda}" stroke-width="0.6"/>'


def texto(x, y, conteudo, tam=12, cor="#9198A1", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" fill="{cor}" {extra}>'
            f'{escape(str(conteudo))}</text>')


def animacao(semanas: int) -> str:
    """Onda em um só sentido: cada semana surge em sequência; no fim do ciclo tudo apaga."""
    css = [f".bloco,.onda{{animation-duration:{CICLO}s;animation-iteration-count:infinite}}",
           ".bloco{transform-box:fill-box;transform-origin:50% 100%;animation-timing-function:ease-out}",
           ".onda{opacity:0;animation-timing-function:linear}"]
    for w in range(semanas):
        p = 2 + 60 * w / max(semanas - 1, 1)  # a onda atravessa em cerca de 6 s
        css.append(
            f"@keyframes b{w}{{0%,{p:.2f}%{{transform:scaleY(0);opacity:0}}"
            f"{p + 3:.2f}%{{transform:scaleY(1.25);opacity:1}}"
            f"{p + 7:.2f}%,95%{{transform:scaleY(1);opacity:1}}"
            f"100%{{transform:scaleY(1);opacity:0}}}}"
            f"@keyframes o{w}{{0%,{p:.2f}%{{opacity:0}}{p + 2:.2f}%{{opacity:.55}}"
            f"{p + 9:.2f}%,100%{{opacity:0}}}}"
            f".b{w}{{animation-name:b{w}}}.o{w}{{animation-name:o{w}}}")
    css.append("@media (prefers-reduced-motion:reduce){.bloco,.onda{animation:none}}")
    return "<style>" + "".join(css) + "</style>"


def gerar_svg(usuario: str, dias: dict, inicio: date, fim: date) -> str:
    valores = [dias[inicio + timedelta(i)][0] for i in range((fim - inicio).days + 1)]
    total = sum(valores)
    ativos = sum(v > 0 for v in valores)
    maior = atual = 0
    for v in valores:
        atual = atual + 1 if v else 0
        maior = max(maior, atual)
    media = f"{total / ativos:.1f}".replace(".", ",") if ativos else "0"
    pico = max(valores) or 1
    milhar = lambda n: f"{n:,}".replace(",", ".")
    plural = lambda n, um, muitos: um if n == 1 else muitos

    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="450" viewBox="0 0 1050 450" '
        'role="img" aria-labelledby="t" font-family="\'Cascadia Code\', \'JetBrains Mono\', Consolas, monospace">',
        f'<title id="t">{total} contribuições de {escape(usuario)} no último ano</title>',
        '<rect x="1" y="1" width="1048" height="448" rx="14" fill="#0D1117" stroke="#3D444D"/>',
        texto(32, 51, "CONTRIBUIÇÕES NO ÚLTIMO ANO · 3D", 13, "#4493F8",
              'font-weight="700" letter-spacing="1.8"'),
        f'<text x="1018" y="52" text-anchor="end" font-size="14" fill="#9198A1">'
        f'<tspan font-weight="700" fill="#F0F6FC">{milhar(total)}</tspan> '
        f'{plural(total, "contribuição", "contribuições")}</text>',
    ]

    for x, cor, valor, rotulo in (
        (32, "#4493F8", ativos, plural(ativos, "dia ativo", "dias ativos")),
        (199, "#3FB950", f'{maior} {plural(maior, "dia", "dias")}', "maior sequência"),
        (366, "#D29922", media, "média por dia ativo"),
    ):
        s.append(f'<rect x="{x}" y="75" width="22" height="3" rx="1.5" fill="{cor}"/>')
        s.append(texto(x, 108, valor, 23, "#F0F6FC", 'font-weight="800"'))
        s.append(texto(x, 130, rotulo))

    s.append(texto(890, 109, "menos", extra='text-anchor="end"'))
    for i, (topo, _, _) in enumerate(CORES):
        h = 4 + i * 3.5
        s.append(f'<rect x="{899 + i * 18}" y="{110 - h}" width="13" height="{h}" rx="1" fill="{topo}"/>')
    s.append(texto(993, 109, "mais"))
    s.append(texto(1025, 130, "altura = contribuições do dia", extra='text-anchor="end"'))

    semanas = (fim - inicio).days // 7 + 1
    s.append(poligono([ponto(-.3, -.3), ponto(semanas + .3, -.3),
                       ponto(semanas + .3, 7.3), ponto(-.3, 7.3)], "#010409", "#3D444D"))

    s.append(animacao(semanas))

    def quadrado(w, d, h=0):
        cantos = ((w + .08, d + .08), (w + .92, d + .08), (w + .92, d + .92), (w + .08, d + .92))
        return [ponto(*p, h) for p in cantos]

    # Piso completo e, sobre ele, o brilho que marca a passagem da onda
    for i in range(len(valores)):
        s.append(poligono(quadrado(*divmod(i, 7)), CORES[0][0]))
    for w in range(semanas):
        d_fim = min(7, len(valores) - w * 7)
        s.append(f'<g class="onda o{w}">')
        s.append(poligono([ponto(w, 0), ponto(w + 1, 0), ponto(w + 1, d_fim), ponto(w, d_fim)], "#4493F8"))
        s.append("</g>")

    # Blocos de trás para a frente, para se sobreporem corretamente
    for i, v in enumerate(valores):
        data = inicio + timedelta(i)
        w, d = divmod(i, 7)
        dica = f'<title>{data:%d/%m/%Y}: {v} {plural(v, "contribuição", "contribuições")}</title>'
        if not v:
            s.append(f'<g fill-opacity="0">{dica}{poligono(quadrado(w, d), "#000000")}</g>')
            continue
        topo, frente, lado = CORES[max(dias[data][1], 1)]
        h = 7 + ALTURA_MAX * v / pico
        _, b, c, e = quadrado(w, d)
        _, bh, ch, eh = quadrado(w, d, h)
        s.append(f'<g class="bloco b{w}">{dica}'
                 + poligono([e, c, ch, eh], frente)
                 + poligono([b, c, ch, bh], lado)
                 + poligono(quadrado(w, d, h), topo) + "</g>")

    for d, nome in enumerate(("dom", "seg", "ter", "qua", "qui", "sex", "sáb")):
        x, y = ponto(semanas + .3, d + .5)  # à direita, onde os blocos não cobrem
        s.append(texto(x + 10, y + 3, nome, 9))

    # Um rótulo na coluna em que cada mês começa
    marcas = [(0, inicio.month)]
    for i in range(1, len(valores)):
        data = inicio + timedelta(i)
        if data.day == 1:
            marcas.append((i // 7, data.month))
    if len(marcas) > 1 and marcas[1][0] - marcas[0][0] < 2:
        marcas.pop(0)
    for w, mes in marcas:
        x, y = ponto(w + .5, 7.3)
        s.append(texto(x, y + 17, MESES[mes - 1], extra='text-anchor="middle"'))

    s.append(texto(32, 428, f"@{usuario} · {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}", 11, "#656C76"))
    s.append("</svg>")
    return "\n".join(s) + "\n"


def main():
    usuario = sys.argv[1] if len(sys.argv) > 1 else USUARIO
    fim = hoje()
    inicio = fim - timedelta(weeks=52)
    inicio -= timedelta(days=(inicio.weekday() + 1) % 7)  # volta até o domingo
    dias = buscar(usuario, inicio, fim)
    SAIDA.write_text(gerar_svg(usuario, dias, inicio, fim), encoding="utf-8")
    print(f"{SAIDA.name} gerado: {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}")


if __name__ == "__main__":
    main()
