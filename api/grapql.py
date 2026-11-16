import os, json, time, requests
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

URL = "https://api.github.com/graphql"
HEADERS = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
REPO = "scikit-learn/scikit-learn"
OUT = Path("data/raw")

QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 25, after: $cursor) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      __typename
      ... on Issue {
        number createdAt closedAt state
        author { __typename login }
        comments(first: 100) { totalCount nodes { createdAt author { __typename login } } }
        timelineItems(itemTypes: [CLOSED_EVENT], first: 5) {
          nodes { ... on ClosedEvent { createdAt actor { __typename login } } }
        }
      }
      ... on PullRequest {
        number createdAt closedAt mergedAt state
        author { __typename login }
        mergedBy { __typename login }
        comments(first: 100) { totalCount nodes { createdAt author { __typename login } } }
        reviews(first: 100) {
          totalCount
          nodes { submittedAt state author { __typename login } }
        }
      }
    }
  }
  rateLimit { cost remaining resetAt }
}
"""

def run(variables, tentativas=5):
    for i in range(tentativas):
        try:
            r = requests.post(URL, json={"query": QUERY, "variables": variables},
                              headers=HEADERS, timeout=60)
            if r.status_code in (502, 503, 504):
                raise requests.RequestException(f"HTTP {r.status_code}")
            r.raise_for_status()
            data = r.json()
            if "errors" in data and not data.get("data"):
                raise RuntimeError(data["errors"])
            return data["data"]
        except requests.RequestException:
            time.sleep(2 ** i)          # espera exponencial
    raise RuntimeError("Falhou após várias tentativas")

def esperar_se_necessario(rate):
    if rate["remaining"] < rate["cost"] * 2:
        from datetime import datetime, timezone
        reset = datetime.fromisoformat(rate["resetAt"].replace("Z", "+00:00"))
        espera = (reset - datetime.now(timezone.utc)).total_seconds() + 5
        print(f"Limite quase no fim, aguardando {espera:.0f}s")
        time.sleep(max(espera, 0))

def coletar_janela(inicio: date, fim: date, tipo: str):
    q = f"repo:{REPO} {tipo} created:{inicio}..{fim} sort:created-asc"
    cursor, itens = None, []
    while True:
        data = run({"q": q, "cursor": cursor})
        busca = data["search"]
        itens.extend(busca["nodes"])
        esperar_se_necessario(data["rateLimit"])
        if not busca["pageInfo"]["hasNextPage"]:
            break
        cursor = busca["pageInfo"]["endCursor"]
    if busca["issueCount"] > 1000:
        print(f"ATENÇÃO: {inicio}..{fim} tem {busca['issueCount']} itens, use janela menor")
    return itens

def janelas_mensais(ano):
    # Combina os meses de Outubro a Dezembro do ano passado 
    # com os meses de Janeiro a Outubro do ano atual
    from calendar import monthrange
    meses = [(ano - 1, m) for m in range(10, 13)] + [(ano, m) for m in range(1, 11)]
    
    for y, m in meses:
        yield date(y, m, 1), date(y, m, monthrange(y, m)[1])

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for ini, fim in janelas_mensais(2026):
        for tipo in ("is:issue", "is:pr"):
            arq = OUT / f"{ini:%Y-%m}_{tipo[3:]}.json"   # ex.: 2025-01_pr.json
            if arq.exists():
                continue
            itens = coletar_janela(ini, fim, tipo)
            if not itens:
                print(f"{ini:%Y-%m} {tipo}: vazio, não salvei")
                continue
            arq.write_text(json.dumps(itens, ensure_ascii=False), encoding="utf-8")
            print(f"{arq.name}: {len(itens)} itens")