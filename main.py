from graphs.AdjacencyMatrixGraph import AdjacencyMatrixGraph

from algorithms.collaboration import *

import json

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

metadata = Metadata()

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

create_comment_graph()
create_closed_issue_graph()
create_review_graph()
create_consolidated_graph()


#example_graph = AdjacencyMatrixGraph(5)

# Triângulo 0-1-2
#example_graph.addEdge(0, 1)
#example_graph.addEdge(0, 2)
#example_graph.addEdge(1, 2)

# Cauda: 2-3 e 3-4
#example_graph.addEdge(2, 3)
#example_graph.addEdge(3, 4)

#example_graph.showAdjacencyMatrix()

#cc = CoefficientClustering(comments_graph.getMatrix())
#pr = PageRank(matrix=comments_graph.getMatrix(), non_directional=True, labels=comments_graph._labels)