# ==========================================
# GITHUB ACTIVITY 3D
# Calendário tridimensional de contribuições
# ==========================================

import json
import math
import os
import urllib.request
import urllib.error
from getpass import getpass
from pathlib import Path
from html import escape


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

GITHUB_USERNAME = "DedicatedDevExpert"
GITHUB_API_URL = "https://api.github.com/graphql"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "profile" / "github-activity-3d.svg"

WIDTH = 1120
HEIGHT = 720

CELL_WIDTH = 14
CELL_HEIGHT = 7

ORIGIN_X = 170
ORIGIN_Y = 205

MAX_BLOCK_HEIGHT = 25

# A onda percorre o calendário e reinicia em um ciclo de 10 segundos.
WAVE_CYCLE_SECONDS = 10.0
WAVE_SWEEP_SECONDS = 6.8
BLOCK_GROW_SECONDS = 0.38

FONT_SANS = "Inter, Segoe UI, Arial, sans-serif"
FONT_MONO = "Cascadia Code, Consolas, monospace"


# ==========================================
# 2. PALETA OFICIAL DO PROJETO
# ==========================================

COLORS = {
    "background": "#010409",
    "background_secondary": "#0D1117",
    "panel": "#151B23",
    "border": "#3D444D",
    "text": "#F0F6FC",
    "muted": "#9198A1",
    "blue": "#1F6FEB",
    "blue_light": "#4493F8",
    "green": "#238636",
    "green_light": "#3FB950",
    "yellow": "#D29922",
    "gold": "#BB8009",
    "red": "#F85149",
    "white": "#FFFFFF",
    "surface": "#212830",
    "gray": "#808080",
    "gray_muted": "#656C76",
}

# As cores representam níveis crescentes de atividade.
LEVEL_COLORS = {
    "NONE": COLORS["panel"],
    "FIRST_QUARTILE": COLORS["blue"],
    "SECOND_QUARTILE": COLORS["blue_light"],
    "THIRD_QUARTILE": COLORS["green"],
    "FOURTH_QUARTILE": COLORS["green_light"],
}


# ==========================================
# 3. CONSULTA GRAPHQL
# ==========================================

QUERY = """
query($username: String!) {
    user(login: $username) {
        login
        contributionsCollection {
            restrictedContributionsCount
            totalCommitContributions
            totalIssueContributions
            totalPullRequestContributions
            totalPullRequestReviewContributions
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
                months {
                    name
                    firstDay
                    totalWeeks
                    year
                }
            }
        }
    }
}
"""


# ==========================================
# 4. OBTER O TOKEN E CONSULTAR O GITHUB
# ==========================================

def get_github_token():
    """Usa GITHUB_TOKEN no ambiente ou solicita o token localmente."""

    if os.getenv("GITHUB_ACTIONS", "").lower() == "true":
        token = os.getenv("GITHUB_TOKEN", "").strip()
        if not token:
            raise RuntimeError(
                "A variável GITHUB_TOKEN não foi configurada no GitHub Actions."
            )
        return token

    # Na execução local, solicita o token para não reutilizar
    # acidentalmente uma variável antiga do Windows.
    token = getpass("Digite seu GitHub Token: ").strip()

    if not token:
        raise RuntimeError("Nenhum token foi informado.")

    return token


def fetch_github_data():
    token = get_github_token()

    payload = {
        "query": QUERY,
        "variables": {"username": GITHUB_USERNAME},
    }

    request = urllib.request.Request(
        GITHUB_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Erro HTTP {error.code} ao consultar o GitHub: {details}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Falha na conexão com o GitHub: {error.reason}"
        ) from error

    if result.get("errors"):
        raise RuntimeError(
            json.dumps(result["errors"], ensure_ascii=False, indent=2)
        )

    user = result.get("data", {}).get("user")

    if user is None:
        raise RuntimeError("Perfil não encontrado na API do GitHub.")

    return user


# ==========================================
# 5. PREPARAR OS DADOS DIÁRIOS
# ==========================================

def prepare_activity_data(calendar):
    days = []

    for week_index, week in enumerate(calendar["weeks"]):
        for day in week["contributionDays"]:
            days.append({
                "date": day["date"],
                "weekday": int(day["weekday"]),
                "week": week_index,
                "count": int(day["contributionCount"]),
                "level": day["contributionLevel"],
            })

    if not days:
        raise ValueError("A API não retornou dias de contribuição.")

    return days


# ==========================================
# 6. CALCULAR A ALTURA DOS BLOCOS
# ==========================================

def calculate_block_height(count, maximum):
    if count <= 0 or maximum <= 0:
        return 1

    proportion = count / maximum
    height = 3 + (
        math.pow(proportion, 0.65) * (MAX_BLOCK_HEIGHT - 3)
    )

    return round(height, 2)


# ==========================================
# 7. DEFINIR GRADIENTES E ANIMAÇÕES SVG
# ==========================================

def create_definitions():
    return f"""
    <linearGradient id="background-gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{COLORS['background']}"/>
        <stop offset="55%" stop-color="{COLORS['background_secondary']}"/>
        <stop offset="100%" stop-color="{COLORS['panel']}"/>
    </linearGradient>

    <linearGradient id="level-1-gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{COLORS['blue']}"/>
        <stop offset="100%" stop-color="{COLORS['blue_light']}"/>
    </linearGradient>

    <linearGradient id="level-2-gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{COLORS['blue_light']}"/>
        <stop offset="100%" stop-color="{COLORS['green']}"/>
    </linearGradient>

    <linearGradient id="level-3-gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{COLORS['green']}"/>
        <stop offset="100%" stop-color="{COLORS['green_light']}"/>
    </linearGradient>

    <linearGradient id="level-4-gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{COLORS['green_light']}"/>
        <stop offset="100%" stop-color="{COLORS['yellow']}"/>
    </linearGradient>

    <linearGradient id="accent-gradient" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="{COLORS['blue']}"/>
        <stop offset="55%" stop-color="{COLORS['blue_light']}"/>
        <stop offset="100%" stop-color="{COLORS['green_light']}"/>
    </linearGradient>

    """


# ==========================================
# 8. CRIAR AS TRÊS FACES DO BLOCO 3D
# ==========================================

def create_3d_block(day, maximum, total_days):
    week = day["week"]
    weekday = day["weekday"]
    count = day["count"]
    level = day["level"]

    # Projeção isométrica: cada semana avança para a direita
    # e cada dia desce em diagonal.
    center_x = ORIGIN_X + week * CELL_WIDTH - weekday * CELL_WIDTH
    base_y = ORIGIN_Y + week * CELL_HEIGHT + weekday * CELL_HEIGHT

    height = calculate_block_height(count, maximum)

    # Losango superior na posição final.
    top = (
        f"{center_x},{base_y - height} "
        f"{center_x + 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x - 7},{base_y - height + 4}"
    )

    # Faces laterais na posição final.
    left = (
        f"{center_x - 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x},{base_y + 8} "
        f"{center_x - 7},{base_y + 4}"
    )

    right = (
        f"{center_x + 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x},{base_y + 8} "
        f"{center_x + 7},{base_y + 4}"
    )

    gradient_by_level = {
        "FIRST_QUARTILE": "url(#level-1-gradient)",
        "SECOND_QUARTILE": "url(#level-2-gradient)",
        "THIRD_QUARTILE": "url(#level-3-gradient)",
        "FOURTH_QUARTILE": "url(#level-4-gradient)",
    }
    top_fill = gradient_by_level.get(level, LEVEL_COLORS["NONE"])

    if count > 0:
        left_color = COLORS["blue"]
        right_color = COLORS["green"]
        if level == "FOURTH_QUARTILE":
            left_color = COLORS["green"]
            right_color = COLORS["yellow"]
    else:
        left_color = COLORS["background_secondary"]
        right_color = COLORS["panel"]

    # A onda percorre os dias em ordem cronológica. Todas as faces
    # crescem juntas a partir do plano, sem deslocar a base do bloco.
    animations = ""
    if count > 0 and total_days > 1:
        chronological_index = week * 7 + weekday
        start_seconds = (
            chronological_index / (total_days - 1)
        ) * WAVE_SWEEP_SECONDS
        end_seconds = start_seconds + BLOCK_GROW_SECONDS

        start_key = min(start_seconds / WAVE_CYCLE_SECONDS, 0.98)
        end_key = min(end_seconds / WAVE_CYCLE_SECONDS, 0.995)

        # As barras permanecem completas até o fim do ciclo e então
        # retornam ao plano juntas, preparando a próxima onda.
        top_flat = (
            f"{center_x},{base_y} "
            f"{center_x + 7},{base_y + 4} "
            f"{center_x},{base_y + 8} "
            f"{center_x - 7},{base_y + 4}"
        )
        left_flat = (
            f"{center_x - 7},{base_y + 4} "
            f"{center_x},{base_y + 8} "
            f"{center_x},{base_y + 8} "
            f"{center_x - 7},{base_y + 4}"
        )
        right_flat = (
            f"{center_x + 7},{base_y + 4} "
            f"{center_x},{base_y + 8} "
            f"{center_x},{base_y + 8} "
            f"{center_x + 7},{base_y + 4}"
        )

        def animate_points(flat_points, final_points):
            return f'''<animate
                attributeName="points"
                begin="0s"
                dur="{WAVE_CYCLE_SECONDS}s"
                repeatCount="indefinite"
                calcMode="linear"
                keyTimes="0;{start_key:.5f};{end_key:.5f};0.999;1"
                values="{flat_points};{flat_points};{final_points};{final_points};{flat_points}"
            />'''

        animations = (
            animate_points(top_flat, top)
            + animate_points(left_flat, left)
            + animate_points(right_flat, right)
        )

    return f'''
    <g>
        <title>{escape(day["date"])} ({day["date"][8:10]}/{day["date"][5:7]}/{day["date"][0:4]}): {count} contribuições</title>

        <polygon
            points="{left}"
            fill="{left_color}"
            stroke="{COLORS['background']}"
            stroke-width="0.5"
        >{animate_points(left_flat, left) if animations else ""}</polygon>

        <polygon
            points="{right}"
            fill="{right_color}"
            stroke="{COLORS['background']}"
            stroke-width="0.5"
        >{animate_points(right_flat, right) if animations else ""}</polygon>

        <polygon
            points="{top}"
            fill="{top_fill}"
            stroke="{COLORS['border']}"
            stroke-width="0.5"
        >{animate_points(top_flat, top) if animations else ""}</polygon>
    </g>
    '''


# ==========================================
# 9. CRIAR OS RÓTULOS DOS MESES
# ==========================================

def create_calendar_labels(weeks, months):
    """Posiciona meses junto ao calendário e dias na borda isométrica."""

    elements = []
    date_to_position = {}

    for week_index, week in enumerate(weeks):
        for day in week["contributionDays"]:
            date_to_position[day["date"]] = (
                week_index,
                int(day["weekday"]),
            )

    # Abreviações em português para facilitar a leitura do calendário.
    month_names = {
        "January": "Jan", "February": "Fev", "March": "Mar",
        "April": "Abr", "May": "Mai", "June": "Jun",
        "July": "Jul", "August": "Ago", "September": "Set",
        "October": "Out", "November": "Nov", "December": "Dez",
    }

    # Meses alinhados na borda superior (domingo), fora dos blocos.
    positions = [
        (date_to_position[month["firstDay"]][0], month)
        for month in months
        if month["firstDay"] in date_to_position
    ]

    for index, (week_index, month) in enumerate(positions):
        # Um mês parcial com menos de 3 semanas até o próximo
        # ficaria sobreposto; nesse caso o rótulo é omitido.
        if index + 1 < len(positions) and positions[index + 1][0] - week_index < 3:
            continue

        center_x = ORIGIN_X + week_index * CELL_WIDTH + 14
        label_y = ORIGIN_Y + week_index * CELL_HEIGHT - MAX_BLOCK_HEIGHT - 7
        month_name = month_names.get(month["name"], month["name"][:3])

        elements.append(f"""
        <text
            x="{center_x}"
            y="{label_y}"
            text-anchor="middle"
            fill="{COLORS['text']}"
            font-family="{FONT_SANS}"
            font-size="10"
            font-weight="600"
        >{escape(month_name)}</text>
        """)

    # Cada dia é inclinado no mesmo ângulo da sua fileira,
    # o que separa os nomes e evita sobreposição.
    weekdays = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
    angle = math.degrees(math.atan2(CELL_HEIGHT, CELL_WIDTH))
    for weekday, label in enumerate(weekdays):
        x = ORIGIN_X - weekday * CELL_WIDTH - 36
        y = ORIGIN_Y + weekday * CELL_HEIGHT - 15
        elements.append(f"""
        <text
            x="{x}"
            y="{y}"
            transform="rotate({angle:.2f} {x} {y})"
            text-anchor="end"
            dominant-baseline="middle"
            fill="{COLORS['muted']}"
            font-family="{FONT_SANS}"
            font-size="10"
        >{label}</text>
        """)

    return "\n".join(elements)


# ==========================================
# INDICADORES DE ATIVIDADE
# ==========================================

def calculate_stats(days):
    """Retorna dias ativos, maior sequência e média por dia ativo."""

    active_days = 0
    total = 0
    streak = 0
    longest_streak = 0

    for day in sorted(days, key=lambda item: item["date"]):
        if day["count"] > 0:
            active_days += 1
            total += day["count"]
            streak += 1
            longest_streak = max(longest_streak, streak)
        else:
            streak = 0

    average = total / active_days if active_days else 0

    return active_days, longest_streak, average


def create_stats(days):
    active_days, longest_streak, average = calculate_stats(days)

    stats = [
        (str(active_days), "dias ativos", COLORS["blue_light"]),
        (
            f"{longest_streak} {'dia' if longest_streak == 1 else 'dias'}",
            "maior sequência",
            COLORS["green_light"],
        ),
        (
            f"{average:.1f}".replace(".", ","),
            "média por dia ativo",
            COLORS["yellow"],
        ),
    ]

    elements = []

    for index, (value, label, color) in enumerate(stats):
        x = 650 + index * 145

        elements.append(f"""
        <rect x="{x}" y="49" width="18" height="3" rx="1.5" fill="{color}"/>
        <text
            x="{x}"
            y="80"
            fill="{COLORS['text']}"
            font-family="{FONT_MONO}"
            font-size="22"
            font-weight="700"
        >{value}</text>
        <text
            x="{x}"
            y="99"
            fill="{COLORS['muted']}"
            font-family="{FONT_MONO}"
            font-size="10"
        >{label}</text>
        """)

    return "\n".join(elements)


# ==========================================
# 10. CRIAR A LEGENDA
# ==========================================

def create_legend():
    levels = [
        ("Sem atividade", "NONE"),
        ("Baixa", "FIRST_QUARTILE"),
        ("Moderada", "SECOND_QUARTILE"),
        ("Alta", "THIRD_QUARTILE"),
        ("Muito alta", "FOURTH_QUARTILE"),
    ]

    elements = []
    start_x = 635

    for index, (label, level) in enumerate(levels):
        x = start_x + index * 91

        elements.append(f"""
        <rect
            x="{x}"
            y="674"
            width="12"
            height="12"
            rx="2"
            fill="{LEVEL_COLORS[level]}"
        />
        <text
            x="{x + 17}"
            y="685"
            font-size="10"
            fill="{COLORS['muted']}"
            font-family="{FONT_SANS}"
        >{label}</text>
        """)

    return "\n".join(elements)


# ==========================================
# 11. MONTAR O SVG COMPLETO
# ==========================================

def create_svg(width, height, body, title, definitions=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="{width}"
        height="{height}"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-labelledby="svg-title"
    >
        <title id="svg-title">{escape(title)}</title>
        <defs>{definitions}</defs>
        {body}
    </svg>
    """


def generate_svg(user):
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]

    days = prepare_activity_data(calendar)
    maximum = max(day["count"] for day in days)

    # Preserva o intervalo cronológico antes de ordenar por profundidade.
    first_date = min(day["date"] for day in days)
    last_date = max(day["date"] for day in days)

    # A ordem de profundidade evita que as faces dos blocos se sobreponham
    # de maneira incorreta na projeção isométrica.
    ordered_days = sorted(
        days,
        key=lambda day: (day["week"] + day["weekday"], day["week"]),
    )

    blocks = [
        create_3d_block(day, maximum, len(days))
        for day in ordered_days
    ]

    total = calendar["totalContributions"]

    body = f"""
    <rect
        width="{WIDTH}"
        height="{HEIGHT}"
        rx="18"
        fill="url(#background-gradient)"
    />

    <rect
        x="1"
        y="1"
        width="{WIDTH - 2}"
        height="{HEIGHT - 2}"
        rx="18"
        fill="none"
        stroke="{COLORS['border']}"
        stroke-width="1.5"
    />

    <rect
        x="40"
        y="22"
        width="74"
        height="3"
        rx="1.5"
        fill="url(#accent-gradient)"
    />

    <text
        x="40"
        y="52"
        fill="{COLORS['text']}"
        font-family="{FONT_SANS}"
        font-size="22"
        font-weight="700"
    >GITHUB ACTIVITY · 3D</text>

    <text
        x="40"
        y="74"
        fill="{COLORS['muted']}"
        font-family="{FONT_MONO}"
        font-size="11"
    >{escape(user["login"])} · DAILY CONTRIBUTIONS</text>

    <text
        x="40"
        y="112"
        fill="{COLORS['blue_light']}"
        font-family="{FONT_MONO}"
        font-size="27"
        font-weight="700"
    >{total:,}</text>

    <text
        x="40"
        y="132"
        fill="{COLORS['muted']}"
        font-family="{FONT_SANS}"
        font-size="10"
    >CONTRIBUIÇÕES NO PERÍODO</text>

    <text
        x="40"
        y="151"
        fill="{COLORS['muted']}"
        font-family="{FONT_MONO}"
        font-size="9"
    >{first_date} — {last_date}</text>

    {"".join(blocks)}

    {create_calendar_labels(calendar["weeks"], calendar["months"])}

    <text
        x="40"
        y="685"
        fill="{COLORS['muted']}"
        font-family="{FONT_SANS}"
        font-size="10"
    >ALTURA E COR REPRESENTAM A INTENSIDADE DAS CONTRIBUIÇÕES</text>

    {create_legend()}

    {create_stats(days)}
    """

    return create_svg(
        WIDTH,
        HEIGHT,
        body,
        "Calendário tridimensional de atividade do GitHub",
        create_definitions(),
    )


# ==========================================
# 12. SALVAR O CARTÃO
# ==========================================

def save_svg(svg_content):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(svg_content, encoding="utf-8")

    print(f"\nCartão 3D gerado: {OUTPUT_FILE}")


# ==========================================
# 13. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":
    try:
        print(f"\nConsultando atividade no GitHub: {GITHUB_USERNAME}")
        github_data = fetch_github_data()
        svg = generate_svg(github_data)
        save_svg(svg)
        print("\nGeração concluída.")

    except (RuntimeError, ValueError, OSError, KeyError) as error:
        print(f"\nErro: {error}")
        raise
