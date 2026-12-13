from graphs.AdjacencyMatrixGraph import AdjacencyMatrixGraph
from graphs.AdjacencyListGraph import AdjacencyListGraph

from algorithms.collaboration import *

import json, argparse

class Metadata:
    def __init__(self):
        self.issues : dict = None
        self.pull_requests : dict = None

        self.users : dict = dict()
        self.comments_relation : dict = dict()
        self.closed_issue_relation : dict = dict()
        self.review_prs_relation : dict = dict()

        self._get_files()
        
        self._get_comments()
        self._get_closed_issues()
        self._get_review_prs()

    def _get_files(self) -> None:
        with open("data/gold/issues_all.json", "r") as f:
            self.issues = json.load(f)

        with open("data/gold/prs_all.json", "r") as f:
            self.pull_requests = json.load(f)

    def _get_author_login(self, author: dict) -> str:
        return author["login"] if author is not None else "ghost"

    def _get_review_prs(self):
        users : set = set()

        for pr in self.pull_requests:
            pr_author = pr["author"]
            merged_by = pr["mergedBy"] or None

            if pr_author["__typename"] != "User": # não é permitido bots
                continue

            pr_author_login = self._get_author_login(pr_author)
            users.add(pr_author_login)
            
            if merged_by:
                merged_by = self._get_author_login(merged_by)

                if merged_by == pr_author_login:
                    continue

            review_nodes = pr["reviews"]["nodes"]
            review_authors = set()

            for review in review_nodes:
                r_author = review["author"]

                if r_author["__typename"] != "User":
                    continue

                r_author_login = self._get_author_login(r_author)

                users.add(r_author_login)

                if pr_author_login != r_author_login:
                    review_authors.add(r_author_login)

            self.review_prs_relation[pr["number"]] = {"author_login": pr_author_login, "review_authors": review_authors, "merged_by": merged_by}

        users_index = dict()
        index = len(self.users)
        for user in users:
            if user not in self.users:
                users_index[user] = index
                index += 1

        self.users.update(users_index)

    def _get_closed_issues(self):
        for issue in self.issues:
            issue_author = self._get_author_login(issue["author"])

            timeline_nodes = issue["timelineItems"]["nodes"]
            closed_event_login = ""

            if timeline_nodes:
                last_event = timeline_nodes[0]
                actor = last_event["actor"]

                if actor:
                    if actor["__typename"] == "User":
                        actor = self._get_author_login(actor)

                        if actor != issue_author:
                            closed_event_login = actor

            self.closed_issue_relation[issue["number"]] = {"authorlogin": issue_author, "closed_event_login": closed_event_login}

    def _get_comments(self):
        users = set()

        for issue in self.issues:
            issue_author = issue["author"]

            if issue_author:
                if issue_author["__typename"] != "User":
                    continue
            
            issue_author = self._get_author_login(issue["author"])

            users.add(issue_author)

            comment_actors = set()
            comment_nodes = issue["comments"]["nodes"]

            if comment_nodes:
                for comment in comment_nodes:
                    comment_author = comment["author"]

                    if comment_author:
                        if comment_author["__typename"] == "User":
                            comment_author = self._get_author_login(comment_author)

                            users.add(comment_author)

                            if comment_author != issue_author: # loops não são permitidos
                                comment_actors.add(comment_author)

            self.comments_relation[issue["number"]] = {"authorlogin": issue_author, "comment_authors": comment_actors, "type": "issue"}

        for pr in self.pull_requests:
            pr_author = pr["author"]

            if pr_author:
                if pr_author["__typename"] != "User":
                    continue
            
            pr_author = self._get_author_login(pr["author"])

            users.add(pr_author)

            comment_actors = set()
            comment_nodes = pr["comments"]["nodes"]

            if comment_nodes:
                for comment in comment_nodes:
                    comment_author = comment["author"]

                    if comment_author:
                        if comment_author["__typename"] == "User":
                            comment_author = self._get_author_login(comment_author)

                            users.add(comment_author)

                            if comment_author != pr_author: # loops não são permitidos
                                comment_actors.add(comment_author)

            self.comments_relation[pr["number"]] = {"authorlogin": pr_author, "comment_authors": comment_actors, "type": "pull_request"}

        users_index = dict()
        for index, user in enumerate(users, start=len(self.users)):
            if user not in self.users:
                users_index[user] = index

        self.users.update(users_index)

ISSUE_COMMENT_WEIGHT = 2
CLOSED_ISSUE_WEIGHT = 3
REVIEW_WEIGHT = 4
MERGED_WEIGHT = 5

metadata: Metadata | None = None

def getmetadata() -> Metadata:
    global metadata
    if metadata is None:
        metadata = Metadata()
    return metadata

def add_weight(g, u, v, w):
    if g.hasEdge(u, v):
        g.setEdgeWeight(u, v, g.getEdgeWeight(u, v) + w)
    else:
        g.addEdge(u, v)
        g.setEdgeWeight(u, v, w)

def create_comment_graph():
    comment_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))

    for rel in metadata.comments_relation.values():
        v = metadata.users[rel["authorlogin"]] # pega o indice do usuario que criou a issue ou pr

        for c_author in rel["comment_authors"]:
            u = metadata.users[c_author] # pega o indice do usuario que comentou

            add_weight(comment_graph, u, v, ISSUE_COMMENT_WEIGHT)

    print("Grafo de Comentário")
    pr = PageRank(comment_graph.getMatrix(), False, comment_graph._labels).rank
    coef = CoefficientClustering(comment_graph.getMatrix())

    graus = (coef.graph > 0).sum(axis=1)      # A_sim: matriz simetrizada
    clustering = [c if graus[i] >= 2 else None for i, c in enumerate(coef.coefs)]

    comment_graph.exportToGEPHI("raw_comment_graph", labels=comment_graph._labels, node_attrs={"pagerank": list(pr), "clustering": list(clustering)})

    return comment_graph

def create_closed_issue_graph():
    closed_issue_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))

    for rel in metadata.closed_issue_relation.values():
        v = metadata.users[rel["authorlogin"]] # pega o indice do usuario que criou a issue ou pr

        if rel["closed_event_login"] != "":
            u = metadata.users[rel["closed_event_login"]]
            add_weight(closed_issue_graph, u, v, CLOSED_ISSUE_WEIGHT)

    print("Grafo de Fechamento de Issues")
    pr = PageRank(closed_issue_graph.getMatrix(), False, closed_issue_graph._labels).rank
    coef = CoefficientClustering(closed_issue_graph.getMatrix())

    graus = (coef.graph > 0).sum(axis=1)      # A_sim: matriz simetrizada
    clustering = [c if graus[i] >= 2 else None for i, c in enumerate(coef.coefs)]

    closed_issue_graph.exportToGEPHI("raw_closed_issue_graph", labels=closed_issue_graph._labels, node_attrs={"pagerank": list(pr), "clustering": list(clustering)})

def create_review_graph():
    review_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))

    for rel in metadata.review_prs_relation.values():
        v = metadata.users[rel["author_login"]]

        for r_author in rel["review_authors"]:
            u = metadata.users[r_author]
            #print(u, v)
            add_weight(review_graph, u, v, REVIEW_WEIGHT)

        merged_by = rel["merged_by"]

        if merged_by:
            u = metadata.users[merged_by]
            review_graph.addEdge(u, v)
            add_weight(review_graph, u, v, MERGED_WEIGHT)

    print("Grafo de Review")
    pr = PageRank(review_graph.getMatrix(), False, review_graph._labels).rank
    coef = CoefficientClustering(review_graph.getMatrix())

    graus = (coef.graph > 0).sum(axis=1)      # A_sim: matriz simetrizada
    clustering = [c if graus[i] >= 2 else None for i, c in enumerate(coef.coefs)]

    review_graph.exportToGEPHI("raw_review_graph", labels=review_graph._labels, node_attrs={"pagerank": list(pr), "clustering": list(clustering)})

def create_consolidated_graph(limit: int = 1500, comment_limit: int = 2):
    consolidated_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))
    
    comments_relation = metadata.comments_relation
    closed_issues_relation = metadata.closed_issue_relation
    reviews_relation = metadata.review_prs_relation

    # pega os x-limit primeiros de cada relation

    used_users = set()

    c_count, ci_count, r_count, m_count = 0, 0, 0, 0
    
    for comment in comments_relation.values():
        if c_count >= limit:
            print("Atingiu o limite dos comentários!")
            break

        v = metadata.users[comment["authorlogin"]]
        c_authors = list(comment["comment_authors"])[:comment_limit]

        for c_author in c_authors:
            u = metadata.users[c_author]

            if not consolidated_graph.hasEdge(u, v):
                add_weight(consolidated_graph, u, v, ISSUE_COMMENT_WEIGHT)
                c_count += 1

    for event in closed_issues_relation.values():
        if ci_count > limit:
            print("Atingiu o limite máximo para abertura/fechamento de issues!")
            break
        
        v = metadata.users[event["authorlogin"]]

        if event["closed_event_login"]:
            u = metadata.users[event["closed_event_login"]]

            if not consolidated_graph.hasEdge(u, v):
                add_weight(consolidated_graph, u, v, CLOSED_ISSUE_WEIGHT)
                ci_count += 1

    for review in reviews_relation.values():
        if r_count >= limit and m_count >= limit:
            print("Atingiu o limite máximo para as reviews!")
            break
        
        v = metadata.users[review["author_login"]]
        r_authors = list(review["review_authors"])[:comment_limit]

        if r_count < limit:
            for r_author in r_authors:
                u = metadata.users[r_author]

                if not consolidated_graph.hasEdge(u, v):
                    consolidated_graph.addEdge(u, v)
                    add_weight(consolidated_graph, u, v, REVIEW_WEIGHT)
                    r_count += 1

        merged_by = review["merged_by"]

        if merged_by:
            u = metadata.users[merged_by]

            if not consolidated_graph.hasEdge(u, v):
                consolidated_graph.addEdge(u, v)
                add_weight(consolidated_graph, u, v, MERGED_WEIGHT)
                m_count += 1

    print("Grafo Consolidada")
    pr = PageRank(consolidated_graph.getMatrix(), False, consolidated_graph._labels).rank
    coef = CoefficientClustering(consolidated_graph.getMatrix())

    graus = (coef.graph > 0).sum(axis=1)      # A_sim: matriz simetrizada
    clustering = [c if graus[i] >= 2 else None for i, c in enumerate(coef.coefs)]

    consolidated_graph.exportToGEPHI("raw_consolidate_graph", labels=consolidated_graph._labels, node_attrs={"pagerank": list(pr), "clustering": list(clustering)})

    return consolidated_graph

def ler_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Entrada inválida. Digite um número inteiro.")


def ler_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip().replace(",", "."))
        except ValueError:
            print("Entrada inválida. Digite um número.")


def exportar_grafo_usuario(graph):
    nome = input("Nome base do arquivo GEPHI (padrão: custom_graph): ").strip() or "custom_graph"
    labels = getattr(graph, "_labels", None)
    graph.exportToGEPHI(nome, labels=labels)
    print(f"Grafo exportado como '{nome}'.")


def menu_grafo_manual(graph, tipo: str):
    while True:
        print(f"\n=== MENU DO GRAFO ({tipo.upper()}) ===")
        print("[1] Adicionar aresta (u, v)")
        print("[2] Remover aresta (u, v)")
        print("[3] Definir peso da aresta (u, v)")
        print("[4] Consultar peso da aresta (u, v)")
        print("[5] Verificar se existe aresta (u, v)")
        print("[6] Visualizar estrutura do grafo")
        print("[7] Grau de entrada / saída de um vértice")
        print("[8] Verificar se o grafo é conectado")
        if hasattr(graph, "setVertexLabel"):
            print("[9] Definir rótulo de um vértice")
            print("[10] Exportar grafo para GEPHI")
        else:
            print("[9] Exportar grafo para GEPHI")
        print("[0] Sair")

        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                u = ler_int("Digite u: ")
                v = ler_int("Digite v: ")
                graph.addEdge(u, v)
                print(f"Aresta ({u}, {v}) adicionada.")

            elif opcao == "2":
                u = ler_int("Digite u: ")
                v = ler_int("Digite v: ")
                graph.removeEdge(u, v)
                print(f"Aresta ({u}, {v}) removida.")

            elif opcao == "3":
                u = ler_int("Digite u: ")
                v = ler_int("Digite v: ")
                w = ler_float("Digite o peso: ")
                graph.setEdgeWeight(u, v, w)
                print(f"Peso da aresta ({u}, {v}) definido para {w}.")

            elif opcao == "4":
                u = ler_int("Digite u: ")
                v = ler_int("Digite v: ")
                print(f"Peso ({u}, {v}): {graph.getEdgeWeight(u, v)}")

            elif opcao == "5":
                u = ler_int("Digite u: ")
                v = ler_int("Digite v: ")
                print(f"Existe aresta ({u}, {v})? {graph.hasEdge(u, v)}")

            elif opcao == "6":
                if isinstance(graph, AdjacencyMatrixGraph):
                    graph.showAdjacencyMatrix()
                elif isinstance(graph, AdjacencyListGraph):
                    graph.showAdjacencyList()

            elif opcao == "7":
                v = ler_int("Digite o vértice v: ")
                print(f"In-degree de {v}: {graph.getVertexInDegree(v)}")
                print(f"Out-degree de {v}: {graph.getVertexOutDegree(v)}")

            elif opcao == "8":
                print(f"Conectado: {graph.isConnected()}")

            elif opcao == "9" and hasattr(graph, "setVertexLabel"):
                v = ler_int("Digite o vértice v: ")
                label = input("Digite o novo rótulo: ").strip()
                graph.setVertexLabel(v, label)
                print(f"Rótulo do vértice {v} atualizado para '{label}'.")

            elif (opcao == "10" and hasattr(graph, "setVertexLabel")) or (
                opcao == "9" and not hasattr(graph, "setVertexLabel")
            ):
                exportar_grafo_usuario(graph)

            elif opcao == "0":
                print("Encerrando...")
                break

            else:
                print("Opção inválida.")

        except Exception as e:
            print(f"Erro: {e}")


def menu_github():
    getmetadata()  # Garante carregamento dos arquivos JSON do GitHub

    while True:
        print("\n=== MENU GITHUB (SOMENTE VISUALIZAÇÃO E EXPORTAÇÃO) ===")
        print("[1] Ver matriz de adjacência (grafo consolidado)")
        print("[2] Exportar Grafo de Comentários (GEPHI)")
        print("[3] Exportar Grafo de Fechamento de Issues (GEPHI)")
        print("[4] Exportar Grafo de Review (GEPHI)")
        print("[5] Exportar Grafo Consolidado (GEPHI)")
        print("[6] Exportar TODOS os grafos de colaboração (GEPHI)")
        print("[0] Sair")

        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                g = create_consolidated_graph()
                g.showAdjacencyMatrix()
            elif opcao == "2":
                create_comment_graph()
            elif opcao == "3":
                create_closed_issue_graph()
            elif opcao == "4":
                create_review_graph()
            elif opcao == "5":
                limit = ler_int("Limite de registros (padrão 1500): ")
                comment_limit = ler_int("Limite por comentário/review (padrão 2): ")
                create_consolidated_graph(limit=limit, comment_limit=comment_limit)
            elif opcao == "6":
                create_comment_graph()
                create_closed_issue_graph()
                create_review_graph()
                create_consolidated_graph()
            elif opcao == "0":
                print("Encerrando...")
                break
            else:
                print("Opção inválida.")
        except Exception as e:
            print(f"Erro: {e}")


def parse_args():
    parser = argparse.ArgumentParser(description="CLI para manipulação e exportação de grafos.")
    parser.add_argument(
        "tipo",
        choices=["matrix", "list", "github"],
        help="Tipo de grafo/modo: 'matrix', 'list' ou 'github'",
    )
    parser.add_argument(
        "--vertices",
        type=int,
        default=5,
        help="Quantidade de vértices para 'matrix' ou 'list' (padrão: 5)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.tipo in ("matrix", "list"):
        if args.vertices < 0:
            raise ValueError("A quantidade de vértices não pode ser negativa.")

        graph = (
            AdjacencyMatrixGraph(args.vertices)
            if args.tipo == "matrix"
            else AdjacencyListGraph(args.vertices)
        )
        menu_grafo_manual(graph, args.tipo)

    elif args.tipo == "github":
        menu_github()


if __name__ == "__main__":
    main()