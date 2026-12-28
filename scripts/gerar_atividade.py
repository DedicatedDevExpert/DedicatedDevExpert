"""Gera o atividade.svg com as SUAS contribuições no GitHub."""
import json, os, urllib.request
from datetime import datetime, date, time, timedelta
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

FUSO = ZoneInfo("America/Sao_Paulo")
TIPOS = [("totalCommitContributions", "Commits"), ("totalPullRequestContributions", "Pull requests"),
         ("totalIssueContributions", "Issues"), ("totalPullRequestReviewContributions", "Revisões"),
         ("totalRepositoryContributions", "Repositórios criados/forks")]

def ler_token():
    token = os.environ.get("GH_TOKEN", "").strip().strip("\"'")
    if not token.startswith(("ghp_", "github_pat_")) or not token.isascii() or len(token.split()) != 1:
        raise SystemExit("PAINEL_TOKEN inválido: salve no segredo somente o token (ghp_... ou github_pat_...).")
    return token

def api(query, **variaveis):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variaveis}).encode(),
        {"Authorization": "Bearer " + ler_token()})
    with urllib.request.urlopen(req, timeout=60) as r:
        dados = json.load(r)
    if "errors" in dados:  # não salva gráfico com dados incompletos
        raise SystemExit(dados["errors"])
    return dados["data"]

SEMANA = """query($de: DateTime!, $ate: DateTime!) { viewer { contributionsCollection(from: $de, to: $ate) {
  %s
  contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
  commitContributionsByRepository(maxRepositories: 100) {
    contributions { totalCount }
    repository { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
      edges { size node { name color } } } } }
}}}""" % " ".join(t for t, _ in TIPOS)

REPOS = """query($cursor: String) { viewer { repositories(first: 50, after: $cursor,
  ownerAffiliations: OWNER, isFork: false) {
  pageInfo { hasNextPage endCursor }
  nodes { isPrivate stargazerCount forkCount
    forks(first: 1, orderBy: {field: CREATED_AT, direction: DESC}) {
      nodes { createdAt isPrivate owner { login } } } } }}}"""

def coletar():
    hoje = datetime.now(FUSO).date()
    criada = api("{ viewer { createdAt } }")["viewer"]["createdAt"]
    criada = datetime.fromisoformat(criada.replace("Z", "+00:00")).astimezone(FUSO).date()
    inicio = date.fromisoformat(os.environ["INICIO"]) if os.environ.get("INICIO") else criada
    semanas, d = [], inicio
    while d <= hoje:
        fim = min(d + timedelta(days=6 - d.weekday()), hoje)  # até domingo
        c = api(SEMANA, de=datetime.combine(d, time.min, FUSO).isoformat(),
                ate=datetime.combine(fim, time(23, 59, 59), FUSO).isoformat()
                )["viewer"]["contributionsCollection"]
        semanas.append((d, c))
        d = fim + timedelta(days=1)
    repos, cursor = [], None
    while True:
        p = api(REPOS, cursor=cursor)["viewer"]["repositories"]
        repos += p["nodes"]
        if not p["pageInfo"]["hasNextPage"]:
            return inicio, semanas, repos
        cursor = p["pageInfo"]["endCursor"]

def linguagens(c):
    pesos, cores = {}, {}
    for item in c["commitContributionsByRepository"]:
        edges = item["repository"]["languages"]["edges"]
        total = sum(e["size"] for e in edges)
        for e in edges:
            nome = e["node"]["name"]
            cores[nome] = e["node"]["color"] or "#888888"
            pesos[nome] = pesos.get(nome, 0) + item["contributions"]["totalCount"] * e["size"] / total
    return pesos, cores

def desenhar(inicio, semanas, repos):
    dias = [x for _, c in semanas for w in c["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    ativos = [x["date"] for x in dias if x["contributionCount"] > 0]
    if not ativos:
        raise SystemExit("Nenhuma contribuição no período.")
    ultimo = date.fromisoformat(max(ativos))
    semanas = [s for s in semanas if s[0] <= ultimo]
    totais = [c["contributionCalendar"]["totalContributions"] for _, c in semanas]
    topo, passo = max(totais), 720 / len(semanas)
    s, legenda = [], {}
    def texto(x, y, t, cor="#E6E9F0", extra=""):
        s.append(f'<text x="{x}" y="{y}" fill="{cor}" {extra}>{escape(str(t))}</text>')
    texto(24, 34, "ATIVIDADE SEMANAL", "#9D8CFF", 'font-weight="bold"')
    texto(776, 34, f"{inicio:%d/%m/%Y} a {ultimo:%d/%m/%Y} · inclui privados", "#7D8597", 'text-anchor="end"')
    texto(46, 226, 0, "#7D8597", 'text-anchor="end"')
    texto(46, 70, topo, "#7D8597", 'text-anchor="end"')
    mes = None
    for i, ((d, c), n) in enumerate(zip(semanas, totais)):
        x, y = 56 + i * passo, 222.0
        if (d.year, d.month) != mes:
            if mes is None or d.month in (1, 4, 7, 10):
                texto(round(x, 1), 240, f"{d:%m/%y}", "#7D8597", 'font-size="9"')
            mes = (d.year, d.month)
        pesos, cores = linguagens(c)
        partes = [(k, v / sum(pesos.values()), cores[k]) for k, v in pesos.items()] or [("Sem código", 1, "#3B4252")]
        s.append(f"<g><title>Semana de {d:%d/%m/%Y}: {n} contribuições</title>")
        for nome, fatia, cor in partes:
            h = 156 * n / topo * fatia
            if h:
                y -= h
                legenda[nome] = (legenda.get(nome, (0,))[0] + n * fatia, cor)
                s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{passo * .7:.1f}" height="{h:.1f}" fill="{cor}"/>')
        s.append("</g>")
    for i, (nome, (_, cor)) in enumerate(sorted(legenda.items(), key=lambda k: -k[1][0])[:6]):
        s.append(f'<circle cx="{28 + i * 126}" cy="262" r="4" fill="{cor}"/>')
        texto(38 + i * 126, 266, nome)
    soma = {r: sum(c[t] for _, c in semanas) for t, r in TIPOS}
    texto(24, 296, f"Total: {sum(totais)} · Dias ativos: {len(ativos)}")
    texto(24, 316, " · ".join(f"{r}: {v}" for r, v in soma.items()), "#7D8597")
    forks = [f for r in repos if not r["isPrivate"] for f in r["forks"]["nodes"] if not f["isPrivate"]]
    linha = (f"Seus repositórios: {len(repos)} · Estrelas: {sum(r['stargazerCount'] for r in repos)}"
             f" · Forks recebidos: {sum(r['forkCount'] for r in repos)}")
    if forks:
        f = max(forks, key=lambda f: f["createdAt"])
        quando = datetime.fromisoformat(f["createdAt"].replace("Z", "+00:00")).astimezone(FUSO)
        linha += f" · Último público: @{f['owner']['login']} em {quando:%d/%m/%Y}"
    texto(24, 336, linha, "#7D8597")
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="354" viewBox="0 0 800 354" '
            'font-family="Consolas, Menlo, monospace" font-size="11">'
            '<rect width="800" height="354" rx="10" fill="#0F1219"/>\n' + "\n".join(s) + "\n</svg>\n")

if __name__ == "__main__":
    svg = desenhar(*coletar())
    destino = Path(__file__).resolve().parents[1] / "profile" / "atividade.svg"
    with open(destino, "w", encoding="utf-8", newline="\n") as arq:
        arq.write(svg)
    print("Gerado:", destino)
