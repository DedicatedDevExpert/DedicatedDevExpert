# Aula: gráficos SVG atualizados automaticamente no GitHub

## 1. A ideia principal

O SVG serve **para visualização**. Quem atualiza os dados é o **gerador**.

| Peça | Função | Local usado nesta aula |
|---|---|---|
| Gerador (`.py`) | Busca os dados e desenha o SVG | `scripts/` |
| Workflow (`.yml`) | Define quando e como rodar o gerador | `.github/workflows/` |
| Imagem (`.svg`) | Resultado exibido | `profile/` |
| README | Mostra a imagem | raiz |

Fluxo: **agendamento ou botão → workflow → gerador → API do GitHub → SVG → commit → README**

Editar a data direto no SVG não resolve: os dados continuam antigos e a próxima geração apaga a edição.

## 2. Estrutura do repositório

```text
meu-repositorio/
├── .github/workflows/exemplo.yml
├── scripts/gerador.py
├── profile/exemplo.svg      (criado pelo gerador)
└── README.md
```

No README:

```html
<img src="profile/exemplo.svg" width="100%" alt="Contribuições">
```

## 3. O gerador

O exemplo mostra o total de contribuições do último ano.

```python
import json, os, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

# 1. Token recebido do workflow (ou do terminal)
token = os.environ["GH_TOKEN"].strip()

# 2. Datas calculadas a cada execução (horário de Brasília)
hoje = datetime.now(timezone(timedelta(hours=-3))).date()

# 3. Consulta à API (sem datas, retorna o último ano)
consulta = "{ viewer { contributionsCollection { contributionCalendar { totalContributions } } } }"
pedido = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": consulta}).encode(),
    headers={"Authorization": f"Bearer {token}"},
)
with urllib.request.urlopen(pedido, timeout=30) as resposta:
    dados = json.load(resposta)
total = dados["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]

# 4. Desenho do SVG
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="80">
  <rect width="420" height="80" rx="8" fill="#0D1117"/>
  <text x="16" y="34" fill="#F0F6FC">{total} contribuições no último ano</text>
  <text x="16" y="60" fill="#9198A1">Atualizado em {hoje:%d/%m/%Y}</text>
</svg>'''

# 5. Gravação em profile/, independentemente de onde o comando for executado
destino = Path(__file__).resolve().parents[1] / "profile" / "exemplo.svg"
destino.parent.mkdir(exist_ok=True)
destino.write_text(svg, encoding="utf-8")
print("Gerado:", destino)
```

## 4. O workflow

```yaml
name: Atualizar exemplo

on:
  schedule:
    - cron: "17 */6 * * *"     # horário em UTC
  workflow_dispatch:           # cria o botão "Run workflow"

permissions:
  contents: write              # permite salvar o SVG

jobs:
  gerar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 scripts/gerador.py
        env:
          GH_TOKEN: ${{ secrets.PAINEL_TOKEN }}
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add profile/exemplo.svg
          git diff --cached --quiet || (git commit -m "Atualiza exemplo" && git pull --rebase && git push)
```

- **`cron`**: os campos são minuto, hora, dia, mês e dia da semana. O exemplo roda às 03:17, 09:17, 15:17 e 21:17 de Brasília, com possíveis atrasos.
- **`||` no último comando**: o commit só acontece se o SVG tiver mudado.
- **`||` em expressões** como `${{ secrets.GH_TOKEN || github.token }}`: usa o segredo e, se ele estiver vazio, o token automático.

## 5. Token e segredo

**Criar o token**

1. Foto do perfil → **Settings** → **Developer settings**.
2. **Personal access tokens → Tokens (classic) → Generate new token (classic)**.
3. Definir nome e validade, marcar `read:user` e, para dados privados, `repo` (permissão ampla, também permite escrever).
4. Gerar e copiar o valor, que aparece só uma vez.

**Salvar no repositório**

1. Repositório → **Settings** → **Secrets and variables** → **Actions**.
2. **New repository secret**.
3. Nome: `PAINEL_TOKEN` (igual ao do `.yml`). Valor: somente o token, sem aspas, espaços ou Enter.

O token nunca deve ser escrito no código, no SVG, em prints ou em conversas. Em repositório público, os totais exibidos no gráfico ficam visíveis para todos.

**Quando vencer:** usar **Regenerate** no token, copiar o novo valor e editar o segredo. O código não muda.

## 6. Teste no computador (opcional, PowerShell)

```powershell
$env:GH_TOKEN = Read-Host "Cole o token"
python scripts/gerador.py
Remove-Item Env:GH_TOKEN
```

## 7. Envio ao GitHub

```powershell
git add scripts/gerador.py .github/workflows/exemplo.yml
git commit -m "Adiciona gerador de exemplo"
git pull --rebase
git push
```

## 8. Execução do workflow

1. Abrir a aba **Actions** do repositório.
2. Selecionar **Atualizar exemplo** na lista da esquerda.
3. Clicar em **Run workflow**, escolher `main` e confirmar.
4. Atualizar a página e abrir a execução do topo.

**Re-run** repete o commit antigo. Depois de corrigir um arquivo, usar sempre **Run workflow**.

Após a primeira configuração, o agendamento roda sozinho, mesmo com o computador desligado. Em repositórios públicos sem atividade por 60 dias, o GitHub pode desativar o agendamento.

## 9. Erros comuns

Para ver o log: abrir a execução, clicar no job e no passo marcado em vermelho.

| Mensagem | Causa | Solução |
|---|---|---|
| `can't open file ... No such file` | Caminho errado no `.yml` | Incluir a pasta, como `scripts/` |
| `Invalid header value` | Segredo com quebra de linha ou texto extra | Salvar novamente só o token |
| `HTTP Error 401` | Token inválido ou vencido | Atualizar o segredo |
| `INSUFFICIENT_SCOPES` | Falta permissão | Ajustar o token |
| `push` rejeitado | Cópia desatualizada | `git pull --rebase` |
| Verde, mas imagem antiga | README aponta para outro arquivo, ou cache | Conferir o caminho e usar Ctrl+F5 |

## 10. O que conta como contribuição

Contam, conforme as regras do GitHub: commits no branch padrão ou `gh-pages`, issues, pull requests, revisões, discussões, criação de repositórios e forks. Clonar e fazer `pull` não contam.

## 11. Checklist

- [ ] Gerador em `scripts/`
- [ ] Workflow em `.github/workflows/`
- [ ] Caminho do SVG igual no gerador, no `.yml` e no README
- [ ] Segredo com o mesmo nome usado no `.yml`
- [ ] Arquivos enviados ao branch `main`
- [ ] Execução verde e data conferida no SVG
