#!/usr/bin/env python3
"""Gera github-stats.svg com dados reais. Uso: GITHUB_TOKEN=... python scripts/generate_stats.py
Prévia sem token: python scripts/generate_stats.py --demo"""
import json, os, random, sys, urllib.request
from collections import Counter
from datetime import date, timedelta
from xml.sax.saxutils import escape

USER = os.getenv("GH_USER", "DedicatedDevExpert")
OUT = "github-stats.svg"
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLORS = ["#010409", "#0D1117", "#151B23", "#3FB950", "#4493F8"]
QUERY = """query($login:String!,$after:String){user(login:$login){
 followers{totalCount}
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}
 repositories(first:100,after:$after,ownerAffiliations:OWNER,privacy:PUBLIC){
  totalCount pageInfo{hasNextPage endCursor} nodes{isFork stargazerCount primaryLanguage{name}}}}}"""

def fetch():
    token = os.environ["GITHUB_TOKEN"]
    after, repos = None, []
    while True:
        body = json.dumps({"query": QUERY, "variables": {"login": USER, "after": after}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", body,
                                     {"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            res = json.load(r)
        if res.get("errors"):
            sys.exit(f"Erro da API: {res['errors']}")
        u = res["data"]["user"]
        page = u["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    weeks = [[(date.fromisoformat(d["date"]), d["contributionCount"], LEVELS.index(d["contributionLevel"]))
              for d in w["contributionDays"]]
             for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]]
    langs = Counter(r["primaryLanguage"]["name"] for r in repos if r["primaryLanguage"] and not r["isFork"])
    return dict(weeks=weeks, langs=langs, repos=page["totalCount"],
                stars=sum(r["stargazerCount"] for r in repos), followers=u["followers"]["totalCount"])

def demo():
    random.seed(7)
    today = date.today()
    d = today - timedelta(days=364)
    d -= timedelta(days=(d.weekday() + 1) % 7)
    weeks = []
    while d <= today:
        if d.weekday() == 6 or not weeks:
            weeks.append([])
        lv = random.choices(range(5), [35, 25, 20, 13, 7])[0]
        weeks[-1].append((d, lv * random.randint(1, 3), lv))
        d += timedelta(days=1)
    return dict(weeks=weeks, langs=Counter({"Python": 12, "Jupyter Notebook": 8, "SQL": 5, "R": 2, "Shell": 1}),
                repos=28, stars=40, followers=15)

def text(x, y, s, size=11, color="#9198A1", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'

def build(data, is_demo):
    days = [d for w in data["weeks"] for d in w]
    total = sum(c for _, c, _ in days)
    active = sum(c > 0 for _, c, _ in days)
    best = run = 0
    for _, c, _ in days:
        run = run + 1 if c else 0
        best = max(best, run)
    current = 0
    past = days if days[-1][1] else days[:-1]  # hoje ainda pode estar vazio
    for _, c, _ in reversed(past):
        if not c:
            break
        current += 1

    bold = 'font-weight="700"'
    o = [text(30, 44, "Painel de dados do GitHub", 23, "#F0F6FC", bold),
         text(30, 66, f"@{USER}, dados, análise e engenharia"),
         text(870, 44, "DEMONSTRAÇÃO: números fictícios" if is_demo else f"Atualizado em {date.today():%d/%m/%Y}",
              11, "#FBBF24" if is_demo else "#1F6FEB", 'text-anchor="end"')]

    # pipeline de dados animado
    o.append('<path d="M100 103H800" stroke="#3FB950" stroke-width="2"/>')
    o.append('<path class="flow" d="M100 103H800" stroke="#1F6FEB" stroke-width="3" stroke-linecap="round"/>')
    for i, name in enumerate(["Coletar", "Transformar", "Analisar", "Visualizar"]):
        x = 30 + i * 233
        o.append(f'<rect x="{x}" y="87" width="141" height="32" rx="16" fill="#010409" stroke="#3FB950"/>')
        o.append(text(x + 70.5, 108, name, 12, "#9198A1", 'text-anchor="middle"'))

    kpis = [("Contribuições em 12 meses", total), ("Dias ativos", active), ("Sequência atual", current),
            ("Maior sequência", best), ("Repositórios públicos", data["repos"]),
            ("Estrelas recebidas", data["stars"]), ("Seguidores", data["followers"])]
    for i, (label, value) in enumerate(kpis):
        x = 30 + i * 121
        o.append(f'<g class="in" style="animation-delay:{i*.08:.2f}s">'
                 + text(x, 160, f"{value:,}".replace(",", "."), 27, "#1F6FEB", bold)
                 + text(x, 179, label.replace(" em 12 meses", " no ano"), 9) + "</g>")

    # calendário
    o.append(text(30, 220, "Atividade diária", 14, "#F0F6FC", bold))
    for row, name in ((1, "Seg"), (3, "Qua"), (5, "Sex")):
        o.append(text(30, 249 + row * 14, name, 9))
    months = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()
    last_month, last_x = None, -99
    for i, week in enumerate(data["weeks"]):
        x = 65 + i * 15.1
        m = week[0][0].month
        if m != last_month and x - last_x > 28:
            o.append(text(round(x, 1), 232, months[m - 1], 9))
            last_x = x
        last_month = m
        o.append(f'<g class="in" style="animation-delay:{i*.02:.2f}s">')
        for d, c, lv in week:
            y = 240 + ((d.weekday() + 1) % 7) * 14
            o.append(f'<rect x="{x:.1f}" y="{y}" width="11" height="11" rx="2" fill="{COLORS[lv]}">'
                     f'<title>{d:%d/%m/%Y}: {c}</title></rect>')
        o.append("</g>")

    # tendência semanal
    o.append(text(30, 375, "Tendência semanal", 14, "#F0F6FC", bold))
    sums = [sum(c for _, c, _ in w) for w in data["weeks"]]
    top = max(sums) or 1
    pts = [(30 + i * 840 / max(len(sums) - 1, 1), 470 - v / top * 75) for i, v in enumerate(sums)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    o.append(f'<path class="in" d="{line} L870 470 L30 470Z" fill="url(#area)"/>')
    o.append(f'<path class="draw" pathLength="1" d="{line}" fill="none" stroke="#1F6FEB" stroke-width="2" stroke-linejoin="round"/>')
    o.append(text(870, 375, f"pico: {top} em uma semana", 10, extra='text-anchor="end"'))

    def bar(x, y, w, delay, color):
        return (f'<rect class="grow" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" '
                f'width="{max(w, 2):.1f}" height="9" rx="4" fill="{color}"/>')

    # dia da semana
    o.append(text(30, 508, "Ritmo por dia da semana", 14, "#F1F5F9", bold))
    by_day = [0] * 7
    for d, c, _ in days:
        by_day[d.weekday()] += c
    for i, name in enumerate("Seg Ter Qua Qui Sex Sáb Dom".split()):
        y = 524 + i * 21
        o += [text(30, y + 9, name, 10), bar(68, y, by_day[i] / (max(by_day) or 1) * 300, i * .08, "#3FB950"),
              text(420, y + 9, by_day[i], 10, "#E2E8F0", 'text-anchor="end"')]

    # linguagens
    o.append(text(480, 508, "Linguagem principal dos repositórios", 14, "#F0F6FC", bold))
    n = sum(data["langs"].values())
    for i, (name, qty) in enumerate(data["langs"].most_common(5)):
        y = 524 + i * 29
        o += [text(480, y + 8, name, 10, "#9198A1"), text(870, y + 8, f"{qty/n:.0%}", 10, extra='text-anchor="end"'),
              bar(480, y + 13, qty / n * 390, i * .1, COLORS[4 - min(i, 3)])]
    if not n:
        o.append(text(480, 535, "Nenhuma linguagem detectada ainda."))

    css = """text{font-family:'Segoe UI',Ubuntu,Arial,sans-serif}
.in{animation:in .6s ease both}
.grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}
.draw{stroke-dasharray:1;animation:draw 2.5s ease-out both}
.flow{stroke-dasharray:2 68;animation:flow 1.6s linear infinite}
@keyframes in{from{opacity:0}}
@keyframes grow{from{transform:scaleX(0)}}
@keyframes draw{from{stroke-dashoffset:1}}
@keyframes flow{to{stroke-dashoffset:-70}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="700" viewBox="0 0 900 700" role="img">\n'
            f'<title>Estatísticas do GitHub de {escape(USER)}</title>\n<style>{css}</style>\n'
            '<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0D1725"/><stop offset="1" stop-color="#151B23"/></linearGradient>'
            '<linearGradient id="area" x2="0" y2="1"><stop stop-color="#4493F6" stop-opacity=".35"/><stop offset="1" stop-color="#4493F8" stop-opacity="0"/></linearGradient></defs>\n'
            '<rect x="1" y="1" width="898" height="698" rx="18" fill="url(#bg)" stroke="#3FB950"/>\n'
            + "\n".join(o) + "\n</svg>\n")

if __name__ == "__main__":
    is_demo = "--demo" in sys.argv
    svg = build(demo() if is_demo else fetch(), is_demo)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("Gerado:", OUT)