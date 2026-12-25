
# ==========================================
# GITHUB ACTIVITY 3D
# Calendário tridimensional de contribuições
# ==========================================

import json
import math
import os
import urllib.request
import urllib.error

from pathlib import Path
from html import escape

from theme import COLORS, FONT_SANS, FONT_MONO, create_svg


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

GITHUB_USERNAME = "DedicatedDevExpert"

GITHUB_API_URL = "https://api.github.com/graphql"

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_FILE = PROJECT_ROOT / "profile" / "github-activity-3d.svg"

WIDTH = 1120
HEIGHT = 620

# Espaçamento entre os blocos
CELL_WIDTH = 14
CELL_HEIGHT = 7

# Posição inicial do calendário
ORIGIN_X = 170
ORIGIN_Y = 115

# Altura máxima dos blocos
MAX_BLOCK_HEIGHT = 25


# ==========================================
# 2. PALETA DOS NÍVEIS DE ATIVIDADE
# ==========================================

LEVEL_COLORS = {
    "NONE": COLORS["panel"],
    "FIRST_QUARTILE": COLORS["petroleum"],
    "SECOND_QUARTILE": COLORS["teal"],
    "THIRD_QUARTILE": COLORS["turquoise"],
    "FOURTH_QUARTILE": COLORS["turquoise_light"],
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
# 4. CONSULTAR A API DO GITHUB
# ==========================================

def fetch_github_data():

    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise RuntimeError(
            "Token GITHUB_TOKEN não encontrado."
        )

    payload = {
        "query": QUERY,
        "variables": {
            "username": GITHUB_USERNAME
        }
    }

    request = urllib.request.Request(
        GITHUB_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/vnd.github+json",
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=30
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

    except urllib.error.HTTPError as error:

        details = error.read().decode("utf-8")

        raise RuntimeError(
            f"Erro HTTP {error.code}: {details}"
        ) from error

    except urllib.error.URLError as error:

        raise RuntimeError(
            f"Falha na conexão: {error.reason}"
        ) from error

    if result.get("errors"):

        raise RuntimeError(
            json.dumps(
                result["errors"],
                ensure_ascii=False,
                indent=2
            )
        )

    user = result.get("data", {}).get("user")

    if user is None:
        raise RuntimeError(
            "Perfil não encontrado na API."
        )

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
                "weekday": day["weekday"],
                "week": week_index,
                "count": day["contributionCount"],
                "level": day["contributionLevel"],
            })

    if not days:
        raise ValueError(
            "A API não retornou dias de contribuição."
        )

    return days


# ==========================================
# 6. CALCULAR A ALTURA DOS BLOCOS
# ==========================================

def calculate_block_height(count, maximum):

    if count == 0 or maximum == 0:
        return 1

    proportion = count / maximum

    height = 3 + (
        math.pow(proportion, 0.65)
        * (MAX_BLOCK_HEIGHT - 3)
    )

    return round(height, 2)


# ==========================================
# 7. CRIAR AS TRÊS FACES DO BLOCO 3D
# ==========================================

def create_3d_block(day, maximum):

    week = day["week"]
    weekday = day["weekday"]

    count = day["count"]
    level = day["level"]

    # Coordenadas isométricas
    center_x = (
        ORIGIN_X
        + week * CELL_WIDTH
        - weekday * CELL_WIDTH
    )

    base_y = (
        ORIGIN_Y
        + week * CELL_HEIGHT
        + weekday * CELL_HEIGHT
    )

    height = calculate_block_height(
        count,
        maximum
    )

    color = LEVEL_COLORS.get(
        level,
        COLORS["panel"]
    )

    # Vértices da parte superior
    top = (
        f"{center_x},{base_y - height} "
        f"{center_x + 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x - 7},{base_y - height + 4}"
    )

    # Face esquerda
    left = (
        f"{center_x - 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x},{base_y + 8} "
        f"{center_x - 7},{base_y + 4}"
    )

    # Face direita
    right = (
        f"{center_x + 7},{base_y - height + 4} "
        f"{center_x},{base_y - height + 8} "
        f"{center_x},{base_y + 8} "
        f"{center_x + 7},{base_y + 4}"
    )

    # Tons das faces laterais
    left_color = color
    right_color = color

    if count > 0:
        left_color = COLORS["petroleum"]
        right_color = COLORS["teal"]

        if level == "FOURTH_QUARTILE":
            left_color = COLORS["turquoise"]
            right_color = COLORS["turquoise_dark"]

    animation = ""

    if count > 0:

        animation = """
        class="active-block"
        """

    block = f"""
    <g {animation}>

        <title>
            {escape(day["date"])}:
            {count} contribuições
        </title>

        <polygon
            points="{left}"
            fill="{left_color}"
            stroke="{COLORS['background']}"
            stroke-width="0.5"
        />

        <polygon
            points="{right}"
            fill="{right_color}"
            stroke="{COLORS['background']}"
            stroke-width="0.5"
        />

        <polygon
            points="{top}"
            fill="{color}"
            stroke="{COLORS['turquoise_light'] if count > 0 else COLORS['border']}"
            stroke-width="0.5"
        />

    </g>
    """

    return block


# ==========================================
# 8. CRIAR OS RÓTULOS DOS MESES
# ==========================================

def create_month_labels(weeks, months):

    elements = []

    date_to_week = {}

    for week_index, week in enumerate(weeks):

        for day in week["contributionDays"]:

            date_to_week[day["date"]] = week_index

    for month in months:

        first_day = month["firstDay"]

        if first_day not in date_to_week:
            continue

        week_index = date_to_week[first_day]

        x = ORIGIN_X + week_index * CELL_WIDTH

        elements.append(
            f"""
            <text
                x="{x}"
                y="72"
                fill="{COLORS['muted']}"
                font-family="{FONT_SANS}"
                font-size="12"
            >{escape(month["name"])}</text>
            """
        )

    return "\n".join(elements)


# ==========================================
# 9. ANIMAÇÕES SVG
# ==========================================

def create_animations():

    return """
    <style>

        .active-block {
            transform-box: fill-box;
            transform-origin: center;
            animation: blockGlow 3.5s ease-in-out infinite;
        }

        @keyframes blockGlow {

            0%, 100% {
                opacity: 0.88;
                filter: brightness(1);
            }

            50% {
                opacity: 1;
                filter: brightness(1.35)
                        drop-shadow(0 0 3px #34C1C6);
            }
        }

    </style>
    """


# ==========================================
# 10. CRIAR A LEGENDA
# ==========================================

def create_legend():

    levels = [
        ("Menos", "NONE"),
        ("Baixo", "FIRST_QUARTILE"),
        ("Moderado", "SECOND_QUARTILE"),
        ("Alto", "THIRD_QUARTILE"),
        ("Muito alto", "FOURTH_QUARTILE"),
    ]

    elements = []

    start_x = 685

    for index, (label, level) in enumerate(levels):

        x = start_x + index * 82

        elements.append(
            f"""
            <rect
                x="{x}"
                y="574"
                width="12"
                height="12"
                rx="2"
                fill="{LEVEL_COLORS[level]}"
            />

            <text
                x="{x + 17}"
                y="585"
                font-size="10"
                fill="{COLORS['muted']}"
                font-family="{FONT_SANS}"
            >{label}</text>
            """
        )

    return "\n".join(elements)


# ==========================================
# 11. GERAR O SVG COMPLETO
# ==========================================

def generate_svg(user):

    collection = user["contributionsCollection"]

    calendar = collection["contributionCalendar"]

    days = prepare_activity_data(calendar)

    maximum = max(
        day["count"] for day in days
    )

    # Organizar os blocos em ordem de profundidade
    days.sort(
        key=lambda day: (
            day["week"] + day["weekday"],
            day["week"]
        )
    )

    blocks = []

    for day in days:

        blocks.append(
            create_3d_block(day, maximum)
        )

    total = calendar["totalContributions"]

    first_date = days[0]["date"]
    last_date = days[-1]["date"]

    body = f"""

    <rect
        width="{WIDTH}"
        height="{HEIGHT}"
        rx="18"
        fill="{COLORS['background']}"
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

    <text
        x="40"
        y="42"
        fill="{COLORS['text']}"
        font-family="{FONT_SANS}"
        font-size="22"
        font-weight="700"
    >GITHUB ACTIVITY · 3D</text>

    <text
        x="40"
        y="65"
        fill="{COLORS['muted']}"
        font-family="{FONT_MONO}"
        font-size="11"
    >{escape(user["login"])} · DAILY CONTRIBUTIONS</text>

    <text
        x="40"
        y="105"
        fill="{COLORS['turquoise_light']}"
        font-family="{FONT_MONO}"
        font-size="25"
        font-weight="700"
    >{total:,}</text>

    <text
        x="40"
        y="124"
        fill="{COLORS['muted']}"
        font-family="{FONT_SANS}"
        font-size="10"
    >CONTRIBUIÇÕES NO PERÍODO</text>

    <text
        x="40"
        y="150"
        fill="{COLORS['muted']}"
        font-family="{FONT_MONO}"
        font-size="9"
    >{first_date} — {last_date}</text>

    {create_month_labels(
        calendar["weeks"],
        calendar["months"]
    )}

    {"".join(blocks)}

    <text
        x="40"
        y="585"
        fill="{COLORS['muted']}"
        font-family="{FONT_SANS}"
        font-size="10"
    >ALTURA E COR REPRESENTAM A INTENSIDADE DAS CONTRIBUIÇÕES</text>

    {create_legend()}

    """

    definitions = create_animations()

    return create_svg(
        WIDTH,
        HEIGHT,
        body,
        "Calendário tridimensional de atividade do GitHub",
        definitions
    )


# ==========================================
# 12. SALVAR O CARTÃO
# ==========================================

def save_svg(svg_content):

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        svg_content,
        encoding="utf-8"
    )

    print(
        f"\nCartão 3D gerado: {OUTPUT_FILE}"
    )


# ==========================================
# 13. EXECUÇÃO PRINCIPAL
# ==========================================

if __name__ == "__main__":

    try:

        print("\nConsultando atividade no GitHub...")

        github_data = fetch_github_data()

        svg = generate_svg(github_data)

        save_svg(svg)

        print("\nGeração concluída.")

    except (RuntimeError, ValueError, OSError, KeyError) as error:

        print(f"\nErro: {error}")
