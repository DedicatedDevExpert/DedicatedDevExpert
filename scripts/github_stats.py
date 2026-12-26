# ==========================================
# GITHUB STATS — dados reais + atualização do SVG
# ==========================================

import json
import os
import urllib.request
import urllib.error
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path
import xml.etree.ElementTree as ET

# ==========================================
# CONFIGURAÇÕES
# ==========================================

GITHUB_USERNAME = "DedicatedDevExpert"
GITHUB_API_URL = "https://api.github.com/graphql"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SVG_FILE = PROJECT_ROOT / "profile" / "github-stats.svg"

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

# ==========================================
# CONSULTA GRAPHQL
# O calendário de contribuições é agregado pelo GitHub.
# O GitHub não revela conteúdo de repositórios privados.
# ==========================================

QUERY = """
query($username: String!) {
  user(login: $username) {
    login
    repositories(
      first: 100,
      privacy: PUBLIC,
      ownerAffiliations: OWNER
    ) {
      totalCount
      nodes {
        stargazerCount
        primaryLanguage { name }
      }
    }
    followers { totalCount }
    following { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            weekday
            contributionCount
            contributionLevel
          }
        }
        months { name firstDay totalWeeks year }
      }
    }
  }
}
"""

# ==========================================
# TOKEN
# Usa a variável GITHUB_TOKEN configurada no Windows.
# Se ela não existir, solicita o token sem exibi-lo.
# ==========================================

def get_github_token():
    # No GitHub Actions, a credencial vem dos Secrets do repositório.
    if os.getenv("GITHUB_ACTIONS") == "true":
        token = os.getenv("GITHUB_TOKEN")
        if not token:
            raise RuntimeError("GITHUB_TOKEN não foi configurado nos Secrets do GitHub.")
        return token.strip()

    # Na execução local, solicitar o token evita reutilizar uma variável
    # de ambiente antiga ou diferente daquela que acabou de ser validada.
    token = getpass("Digite seu GitHub Token: ").strip()

    if not token:
        raise RuntimeError("Nenhum token foi informado.")

    return token


# ==========================================
# CONSULTAR A API
# ==========================================

def fetch_github_data():
    payload = {
        "query": QUERY,
        "variables": {"username": GITHUB_USERNAME}
    }

    request = urllib.request.Request(
        GITHUB_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {get_github_token()}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub respondeu HTTP {error.code}: {details}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Falha de conexão com o GitHub: {error.reason}") from error

    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"], ensure_ascii=False, indent=2))

    user = result.get("data", {}).get("user")
    if not user:
        raise RuntimeError("Perfil não encontrado. Confira GITHUB_USERNAME.")

    return user


# ==========================================
# CÁLCULOS A PARTIR DOS DADOS RECEBIDOS
# ==========================================

def flatten_days(weeks):
    return [
        day
        for week in weeks
        for day in week["contributionDays"]
    ]


def calculate_streaks(days):
    active_dates = {
        date.fromisoformat(day["date"])
        for day in days
        if day["contributionCount"] > 0
    }

    if not active_dates:
        return 0, 0

    ordered = sorted(active_dates)
    longest = current = 1

    for previous, actual in zip(ordered, ordered[1:]):
        if actual == previous + timedelta(days=1):
            current += 1
        else:
            current = 1
        longest = max(longest, current)

    # A sequência atual pode terminar hoje ou ontem.
    today = date.today()
    anchor = today if today in active_dates else today - timedelta(days=1)

    current_streak = 0
    cursor = anchor
    while cursor in active_dates:
        current_streak += 1
        cursor -= timedelta(days=1)

    return current_streak, longest


def collect_metrics(user):
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = flatten_days(calendar["weeks"])

    active_days = sum(day["contributionCount"] > 0 for day in days)
    current_streak, longest_streak = calculate_streaks(days)

    repositories = user["repositories"]["nodes"]
    stars = sum(repo["stargazerCount"] for repo in repositories)

    weekday_totals = [0] * 7
    for day in days:
        weekday_totals[day["weekday"]] += day["contributionCount"]

    weekly_totals = [
        sum(day["contributionCount"] for day in week["contributionDays"])
        for week in calendar["weeks"]
    ]

    language_counts = {}
    for repo in repositories:
        language = (repo.get("primaryLanguage") or {}).get("name")
        if language:
            language_counts[language] = language_counts.get(language, 0) + 1

    languages = sorted(
        language_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    return {
        "calendar": calendar,
        "days": days,
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "stars": stars,
        "weekday_totals": weekday_totals,
        "weekly_totals": weekly_totals,
        "languages": languages,
        "language_total": sum(language_counts.values()),
        "repositories": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
    }


# ==========================================
# FUNÇÕES AUXILIARES PARA EDITAR O SVG
# ==========================================

def tag(name):
    return f"{{{NS}}}{name}"


def all_text(root):
    return [
        element for element in root.iter(tag("text"))
        if element.text and element.text.strip()
    ]


def find_text(root, content):
    for element in all_text(root):
        if element.text.strip() == content:
            return element
    return None


def set_metric(root, label, value):
    label_element = find_text(root, label)
    if label_element is None:
        raise ValueError(f"Rótulo não encontrado no SVG: {label}")

    parent = next(
        (node for node in root.iter()
         if label_element in list(node)),
        None
    )
    if parent is None:
        raise ValueError(f"Grupo do indicador não encontrado: {label}")

    value_element = next(
        (child for child in list(parent)
         if child.tag == tag("text") and child is not label_element),
        None
    )
    if value_element is None:
        raise ValueError(f"Valor do indicador não encontrado: {label}")

    value_element.text = str(value)


def add_title(parent, x, y, value):
    element = ET.SubElement(parent, tag("title"))
    element.text = value


def remove_calendar_groups(root):
    # As semanas antigas são grupos animados com retângulos.
    for child in list(root):
        if child.tag != tag("g"):
            continue
        rects = child.findall(f".//{tag('rect')}")
        if rects and any(230 <= float(rect.get("y", 0)) <= 330 for rect in rects):
            root.remove(child)

    # Remover os nomes de mês antigos para recriá-los com as datas da API.
    for element in list(root):
        if element.tag == tag("text") and element.get("y") == "232":
            root.remove(element)


def render_calendar(root, calendar):
    weeks = calendar["weeks"]
    remove_calendar_groups(root)

    month_names = {
        "January": "Jan", "February": "Fev", "March": "Mar",
        "April": "Abr", "May": "Mai", "June": "Jun",
        "July": "Jul", "August": "Ago", "September": "Set",
        "October": "Out", "November": "Nov", "December": "Dez"
    }

    first_day_to_week = {}
    for week_index, week in enumerate(weeks):
        for day in week["contributionDays"]:
            first_day_to_week[day["date"]] = week_index

    for month in calendar["months"]:
        # O rótulo fica na primeira coluna que começa dentro do mês.
        # Isso evita sobrepor dois nomes quando o mês começa no meio da semana.
        month_start = date.fromisoformat(month["firstDay"])
        first_sunday = month_start + timedelta(days=(6 - month_start.weekday()) % 7)
        label_date = first_sunday.isoformat()
        week_index = first_day_to_week.get(label_date)
        if week_index is None:
            week_index = first_day_to_week.get(month["firstDay"])
        if week_index is None:
            continue
        x = 65 + week_index * 15.1
        label = month_names.get(month["name"], month["name"][:3])
        text = ET.Element(tag("text"), {
            "x": f"{x:.1f}", "y": "232",
            "font-size": "9", "fill": "#9198A1"
        })
        text.text = label
        # Insert month labels before the contribution columns.
        insert_at = next(
            (i for i, child in enumerate(list(root))
             if child.tag == tag("text") and child.get("y") == "220"),
            len(root)
        )
        root.insert(insert_at, text)

    for week_index, week in enumerate(weeks):
        group = ET.SubElement(root, tag("g"), {
            "class": "in",
            "style": f"animation-delay:{week_index * 0.02:.2f}s"
        })

        x = 65 + week_index * 15.1
        for day in week["contributionDays"]:
            y = 240 + day["weekday"] * 14
            level = day["contributionLevel"]
            level_id = {
                "NONE": "level-0",
                "FIRST_QUARTILE": "level-1",
                "SECOND_QUARTILE": "level-2",
                "THIRD_QUARTILE": "level-3",
                "FOURTH_QUARTILE": "level-4"
            }.get(level, "level-0")

            rect = ET.SubElement(group, tag("rect"), {
                "x": f"{x:.1f}", "y": str(y),
                "width": "11", "height": "11",
                "rx": "2", "fill": f"url(#{level_id})"
            })
            add_title(
                rect, x, y,
                f"{date.fromisoformat(day['date']).strftime('%d/%m/%Y')}: "
                f"{day['contributionCount']} contribuições"
            )


def render_weekly_trend(root, metrics):
    weekly = metrics["weekly_totals"]
    if not weekly:
        return

    maximum = max(weekly) or 1
    points = []
    for index, value in enumerate(weekly):
        x = 30 + index * (840 / max(len(weekly) - 1, 1))
        y = 465 - (value / maximum) * 70
        points.append((x, y))

    line = " ".join(
        f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}"
        for i, (x, y) in enumerate(points)
    )
    area = f"{line} L870 470 L30 470Z"

    paths = [
        element for element in root.findall(tag("path"))
        if element.get("class") in ("in", "draw")
    ]
    if len(paths) >= 2:
        paths[0].set("d", area)
        paths[1].set("d", line)
        paths[1].set("stroke", "url(#flow-gradient)")

    peak = max(weekly)
    peak_text = next(
        (e for e in all_text(root)
         if (e.text or "").strip().startswith("pico:")
         or (e.text or "").strip() == "Aguardando atualização da API"),
        None
    )
    if peak_text is not None:
        peak_text.text = f"pico: {peak} contribuições em uma semana"


def render_weekday_bars(root, metrics):
    labels = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    totals = metrics["weekday_totals"]
    maximum = max(totals) or 1

    for index, (label, total) in enumerate(zip(labels, totals)):
        y_text = str(533 + index * 21)
        value_element = next(
            (e for e in all_text(root)
             if e.get("x") == "420" and e.get("y") == y_text),
            None
        )
        bar = next(
            (e for e in root.findall(tag("rect"))
             if e.get("x") == "68" and e.get("y") == str(524 + index * 21)),
            None
        )
        if value_element is not None:
            value_element.text = str(total)
        if bar is not None:
            bar.set("width", f"{(total / maximum) * 300:.1f}")
            bar.set("fill", "url(#bar-gradient)")


def render_languages(root, metrics):
    languages = metrics["languages"]
    total = metrics["language_total"] or 1
    existing_names = [
        e for e in all_text(root)
        if e.get("x") == "480" and e.get("y") in
        {str(532 + i * 29) for i in range(5)}
    ]
    existing_percent = [
        e for e in all_text(root)
        if e.get("x") == "870" and e.get("y") in
        {str(532 + i * 29) for i in range(5)}
    ]
    existing_bars = [
        e for e in root.findall(tag("rect"))
        if e.get("x") == "480" and e.get("y") in
        {str(537 + i * 29) for i in range(5)}
    ]

    for i in range(5):
        if i < len(languages):
            name, count = languages[i]
            percentage = round(count / total * 100)
            if i < len(existing_names):
                existing_names[i].text = name
            if i < len(existing_percent):
                existing_percent[i].text = f"{percentage}%"
            if i < len(existing_bars):
                existing_bars[i].set("width", f"{167.1 * percentage / 43:.1f}")
                existing_bars[i].set("fill", "url(#lang-gradient)")
        else:
            if i < len(existing_names):
                existing_names[i].text = "—"
            if i < len(existing_percent):
                existing_percent[i].text = "—"
            if i < len(existing_bars):
                existing_bars[i].set("width", "0")


# ==========================================
# ATUALIZAR O CARTÃO
# ==========================================

def update_svg(user):
    metrics = collect_metrics(user)
    tree = ET.parse(SVG_FILE)
    root = tree.getroot()

    set_metric(root, "Contribuições no ano", metrics["calendar"]["totalContributions"])
    set_metric(root, "Dias ativos", metrics["active_days"])
    set_metric(root, "Sequência atual", metrics["current_streak"])
    set_metric(root, "Maior sequência", metrics["longest_streak"])
    set_metric(root, "Repositórios públicos", metrics["repositories"])
    set_metric(root, "Estrelas recebidas", metrics["stars"])
    set_metric(root, "Seguidores", metrics["followers"])

    render_calendar(root, metrics["calendar"])
    render_weekly_trend(root, metrics)
    render_weekday_bars(root, metrics)
    render_languages(root, metrics)

    tree.write(SVG_FILE, encoding="utf-8", xml_declaration=True)
    print(f"\nSVG atualizado com dados reais: {SVG_FILE}")
    print(f"Contribuições: {metrics['calendar']['totalContributions']}")
    print(f"Dias ativos: {metrics['active_days']}")
    print(f"Repositórios públicos: {metrics['repositories']}")
    print(f"Estrelas recebidas: {metrics['stars']}")
    print("Linguagens por repositório:", metrics["languages"])


# ==========================================
# EXECUÇÃO
# ==========================================

if __name__ == "__main__":
    try:
        print(f"Consultando o GitHub: {GITHUB_USERNAME}")
        github_user = fetch_github_data()
        update_svg(github_user)
    except (RuntimeError, ValueError, OSError, KeyError) as error:
        print(f"\nNão foi possível atualizar o cartão: {error}")
        raise
