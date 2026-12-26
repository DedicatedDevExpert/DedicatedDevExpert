# ==========================================
# ETAPA 1: Bibliotecas
# ==========================================

import json
import os
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

# ==========================================
# ETAPA 2: Configurações da API
# ==========================================

GITHUB_USERNAME = "DedicatedDevExpert"

GITHUB_API_URL = "https://api.github.com/graphql"

# ==========================================
# CONFIGURAÇÕES DOS ARQUIVOS SVG
# ==========================================

SVG_TEMPLATE = "profile/stats-template.svg"

SVG_OUTPUT = "profile/stats-card.svg"

# ==========================================
# ETAPA 3: Consulta GraphQL
# ==========================================

QUERY = """
query($username: String!) {
    user(login: $username) {
        login

        repositories(
            first: 1,
            privacy: PUBLIC,
            ownerAffiliations: OWNER
        ) {
            totalCount
        }

        followers {
            totalCount
        }

        following {
            totalCount
        }

        contributionsCollection {
            contributionCalendar {
                totalContributions

                weeks {
                    contributionDays {
                        date
                        weekday
                        contributionCount
                        contributionLevel
                        color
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
# ETAPA 4: Obter o token de autenticação
# ==========================================


# ==========================================
# 4. CONSULTAR A API DO GITHUB
# ==========================================

from getpass import getpass


def get_github_token():

    from getpass import getpass

    print("\nAutenticação do GitHub")

    token = getpass(
        "Digite seu GitHub Token: "
    ).strip()

    if not token:
        raise RuntimeError(
            "Nenhum token foi informado."
        )

    return token


def fetch_github_data():

    token = get_github_token()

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
# FUNÇÃO AUXILIAR: Preparar células do calendário
# ==========================================

def prepare_contribution_cells(weeks):

    cells = []

    # Percorrer cada semana do calendário
    for week_index, week in enumerate(weeks):

        # Percorrer os dias da semana
        for day in week["contributionDays"]:

            cell = {
                "date": day["date"],
                "x": week_index * 12,
                "y": day["weekday"] * 12,
                "contribution_count": day["contributionCount"],
                "level": day["contributionLevel"]
            }

            cells.append(cell)

    return cells
# ==========================================
# FUNÇÃO AUXILIAR: Carregar modelo SVG
# ==========================================

def load_svg_template():

    # Abrir e interpretar o arquivo SVG
    tree = ET.parse(SVG_TEMPLATE)

    # Obter o elemento principal do documento
    root = tree.getroot()

    return tree, root
# ==========================================
# FUNÇÃO AUXILIAR: Localizar grupo de contribuições
# ==========================================

def find_contribution_group(root):

    # Localizar o grupo que receberá as células
    contribution_group = root.find(
        ".//*[@id='contribution-cells']"
    )

    # Verificar se o grupo foi encontrado
    if contribution_group is None:
        raise ValueError(
            "Grupo contribution-cells não encontrado no SVG."
        )

    return contribution_group


# ==========================================
# ETAPA 5.X: Atualizar indicadores do GitHub
# ==========================================

def update_metric_values(root, user):

    # Dicionário com os IDs do SVG e seus respectivos valores
    metrics = {
        "repositories-count": user["repositories"]["totalCount"],
        "followers-count": user["followers"]["totalCount"],
        "following-count": user["following"]["totalCount"]
    }

    # Percorre cada indicador para atualizar o SVG
    for element_id, value in metrics.items():

        # Localiza o elemento pelo ID
        element = root.find(f".//*[@id='{element_id}']")

        # Verifica se o elemento existe
        if element is None:
            raise ValueError(
                f"Indicador não encontrado no SVG: {element_id}"
            )

        # Substitui o conteúdo pelo valor real
        element.text = str(value)

# ==========================================
# FUNÇÃO AUXILIAR: Adicionar dias da semana
# ==========================================

def add_weekday_labels(root):

    # Localizar o grupo que receberá os dias da semana
    weekday_group = root.find(
        ".//*[@id='weekday-labels']"
    )

    # Verificar se o grupo foi encontrado
    if weekday_group is None:
        raise ValueError(
            "Grupo weekday-labels não encontrado no SVG."
        )

    # Identificar o namespace do documento SVG
    namespace = weekday_group.tag.split("}")[0].strip("{")

    # Definir a tag XML para os elementos de texto
    text_tag = f"{{{namespace}}}text"

    # Remover rótulos anteriores para evitar duplicações
    for child in list(weekday_group):
        weekday_group.remove(child)

    # Definir os dias que serão exibidos e suas posições
    weekdays = [
        {"label": "Seg", "y": 21},
        {"label": "Qua", "y": 45},
        {"label": "Sex", "y": 69}
    ]

    # Criar os elementos de texto no SVG
    for day in weekdays:

        text_element = ET.SubElement(
            weekday_group,
            text_tag,
            {
                "x": "43",
                "y": str(day["y"])
            }
        )

        text_element.text = day["label"]
        

# ==========================================
# FUNÇÃO AUXILIAR: Adicionar nomes dos meses
# ==========================================

def add_month_labels(root, weeks, months):

    # Localizar o grupo que receberá os nomes dos meses
    month_group = root.find(
        ".//*[@id='month-labels']"
    )

    # Verificar se o grupo foi encontrado
    if month_group is None:
        raise ValueError(
            "Grupo month-labels não encontrado no SVG."
        )

    # Identificar o namespace do documento SVG
    namespace = month_group.tag.split("}")[0].strip("{")

    # Definir a tag XML para os elementos de texto
    text_tag = f"{{{namespace}}}text"

    # Remover rótulos anteriores para evitar duplicações
    for child in list(month_group):
        month_group.remove(child)

    # Criar um dicionário relacionando datas às semanas
    date_to_week = {}

    for week_index, week in enumerate(weeks):

        for day in week["contributionDays"]:

            date_to_week[day["date"]] = week_index

    # Percorrer os meses retornados pela API
    for month in months:

        # Obter o primeiro dia do mês
        first_day = month["firstDay"]

        # Verificar se essa data está dentro do calendário
        if first_day not in date_to_week:
            continue

        # Descobrir a coluna correspondente ao mês
        week_index = date_to_week[first_day]

        # Calcular a posição horizontal do rótulo
        x_position = week_index * 12

        # Criar o elemento de texto no SVG
        text_element = ET.SubElement(
            month_group,
            text_tag,
            {
                "x": str(x_position),
                "y": "260"
            }
        )

        # Inserir o nome do mês
        text_element.text = month["name"]

# ==========================================
# FUNÇÃO AUXILIAR: Criar células no SVG
# ==========================================

def add_contribution_cells(group, cells):
    
    
    # Relacionar os níveis da API aos gradientes do SVG
    level_mapping = {
        "NONE": "level-0",
        "FIRST_QUARTILE": "level-1",
        "SECOND_QUARTILE": "level-2",
        "THIRD_QUARTILE": "level-3",
        "FOURTH_QUARTILE": "level-4"
    }

    # Identificar o namespace utilizado pelo SVG
    namespace = group.tag.split("}")[0].strip("{")

    # Definir a tag rect dentro do namespace
    rect_tag = f"{{{namespace}}}rect"

    # Limpar células anteriores, evitando duplicações
    for child in list(group):
        group.remove(child)

    # Criar um quadradinho para cada dia
    for cell in cells:

        level_id = level_mapping[cell["level"]]

        ET.SubElement(
            group,
            rect_tag,
            {
                "x": str(cell["x"]),
                "y": str(cell["y"]),
                "width": "10",
                "height": "10",
                "rx": "2",
                "fill": f"url(#{level_id})"
            }
        )
# ==========================================
# FUNÇÃO AUXILIAR: Atualizar cartão SVG
# ==========================================

def update_svg_card(weeks, months, user):

    # Preparar as coordenadas das células
    cells = prepare_contribution_cells(weeks)

    # Carregar o modelo SVG
    tree, root = load_svg_template()

    # Localizar o grupo de contribuições
    contribution_group = find_contribution_group(root)

    # Atualizar os indicadores do GitHub
    update_metric_values(root, user)

    # Inserir as células no SVG
    add_contribution_cells(contribution_group, cells)

    # Inserir os dias da semana no SVG
    add_weekday_labels(root)

    # Inserir os nomes dos meses no SVG
    add_month_labels(root, weeks, months)

    # Salvar o SVG atualizado
    tree.write(
        SVG_OUTPUT,
        encoding="utf-8",
        xml_declaration=True
    )

    print(f"\nCartão SVG atualizado: {SVG_OUTPUT}")
# ==========================================
# ETAPA 6: Exibir estatísticas no terminal
# ==========================================

def display_github_data(user):

    print("\n" + "=" * 40)
    print("       GITHUB STATISTICS")
    print("=" * 40)

    print(f"Perfil: {user['login']}")

    print(
        f"Repositórios públicos: "
        f"{user['repositories']['totalCount']}"
    )

    print(
        f"Followers: "
        f"{user['followers']['totalCount']}"
    )

    print(
        f"Following: "
        f"{user['following']['totalCount']}"
    )

    # ==========================================
    # ETAPA 7: Exibir resumo do calendário
    # ==========================================

    calendar = user["contributionsCollection"]["contributionCalendar"]

    weeks = calendar["weeks"]
    
    # ==========================================
    # TESTE: Conferir coordenadas das células
    # ==========================================

    cells = prepare_contribution_cells(weeks)

    print("\nCOORDENADAS DAS CÉLULAS")

    for cell in cells[:10]:
        print(
            f"Data: {cell['date']} | "
            f"X: {cell['x']} | "
            f"Y: {cell['y']} | "
            f"Contribuições: {cell['contribution_count']} | "
            f"Nível: {cell['level']}"
        )

    print(f"\nTotal de células preparadas: {len(cells)}")

    total_days = sum(
        len(week["contributionDays"])
        for week in weeks
    )

    print("\nGITHUB CONTRIBUTIONS")
    print(f"Total de contribuições: {calendar['totalContributions']}")
    print(f"Quantidade de semanas: {len(weeks)}")
    print(f"Quantidade de dias: {total_days}")

    # Conferir a primeira e a última data recebida
    first_day = weeks[0]["contributionDays"][0]
    last_week = weeks[-1]["contributionDays"]
    last_day = last_week[-1]

    print(f"Primeira data: {first_day['date']}")
    print(f"Última data: {last_day['date']}")

    # ==========================================
    # ETAPA 7.1: Inspecionar os dados diários
    # ==========================================

    print("\nAMOSTRA DE CONTRIBUIÇÕES")

    sample_days = [
        day
        for week in weeks
        for day in week["contributionDays"]
    ][:10]

    for day in sample_days:
        print(
            f"Data: {day['date']} | "
            f"Dia da semana: {day['weekday']} | "
            f"Contribuições: {day['contributionCount']} | "
            f"Nível: {day['contributionLevel']}"
        )

    print(
        f"\nDias na primeira semana: "
        f"{len(weeks[0]['contributionDays'])}"
    )

    print(
        f"Dias na última semana: "
        f"{len(weeks[-1]['contributionDays'])}"
    )

    # ==========================================
    # ETAPA 7.2: Analisar níveis de contribuição
    # ==========================================

    print("\nDISTRIBUIÇÃO DOS NÍVEIS DE CONTRIBUIÇÃO")

    level_counts = {}

    for week in weeks:
        for day in week["contributionDays"]:

            level = day["contributionLevel"]

            level_counts[level] = level_counts.get(level, 0) + 1

    for level, quantity in level_counts.items():
        print(f"{level}: {quantity} dias")

    # ==========================================
    # ETAPA 7.3: Informações dos meses
    # ==========================================

    print("\nMESES DO CALENDÁRIO")

    months = calendar["months"]

    for month in months:
        print(
            f"Mês: {month['name']} | "
            f"Primeiro dia: {month['firstDay']} | "
            f"Semanas: {month['totalWeeks']} | "
            f"Ano: {month['year']}"
        )

    print("=" * 40)
# ==========================================
# ETAPA 8: Execução principal
# ==========================================



if __name__ == "__main__":

    try:
        # Consultar os dados do GitHub
        github_data = fetch_github_data()

        # Exibir os resultados
        display_github_data(github_data)

        # ==========================================
        # ATUALIZAR CARTÃO SVG
        # ==========================================

        calendar = github_data["contributionsCollection"]["contributionCalendar"]

        update_svg_card(
                        calendar["weeks"],
                        calendar["months"],
                        github_data
                       )

    except (RuntimeError, ValueError, OSError) as error:
        print(f"\nErro: {error}")