import os, json, requests
from dotenv import load_dotenv
load_dotenv()

URL = "https://api.github.com/graphql"
H = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}

def gql(query, variables=None):
    r = requests.post(URL, json={"query": query, "variables": variables or {}}, headers=H)
    return r.json()

# 1) o repositório é acessível por este token?
print(json.dumps(gql("""
{ repository(owner:"scikit-learn", name:"scikit-learn") {
    nameWithOwner stargazerCount
    issues { totalCount } pullRequests { totalCount } } }
"""), indent=2))

# 2) variações da busca
SEARCH = "query($q:String!){ search(query:$q, type:ISSUE, first:1){ issueCount } }"
for q in [
    "repo:scikit-learn/scikit-learn",
    "repo:scikit-learn/scikit-learn is:pr",
    "repo:scikit-learn/scikit-learn created:>=2025-01-01",
    "repo:scikit-learn/scikit-learn created:2025-01-01..2025-01-31",
    "org:scikit-learn is:pr",
]:
    d = gql(SEARCH, {"q": q})
    print(q, "->", d.get("data", d))