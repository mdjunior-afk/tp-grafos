from graphs.AdjacencyMatrixGraph import AdjacencyMatrixGraph

import json

ISSUE_COMMENT_WEIGHT = 2
ISSUE_CLOSED_EVENT_WEIGHT = 3

class IssuesGraph:
    def __init__(self):
        pass

    @staticmethod
    def _get_all_users():
        def _get_author_login(author: dict):
            return author["login"] if author is not None else "ghost"
        users = set()
        relation = dict()

        with open("data/gold/issues_all.json", "r") as f:
            issues = json.load(f)

        for issue in issues:
            author = issue["author"]
            authorlogin = _get_author_login(author)

            users.add(authorlogin)

            comment_actors = set()
            comment_nodes = issue["comments"]["nodes"]

            if comment_nodes:
                for comment in comment_nodes:
                    c_author = comment["author"]

                    if c_author:
                        if c_author["__typename"] == "User":
                            c_authorlogin = _get_author_login(c_author)

                            users.add(c_authorlogin)

                            if c_authorlogin != authorlogin:
                                comment_actors.add(c_authorlogin)

            timeline_nodes = issue["timelineItems"]["nodes"]
            closed_event_login = ""
            if timeline_nodes:
                last_event = timeline_nodes[0]
                t_actor = last_event["actor"]

                if t_actor:
                    if t_actor["__typename"] == "User":
                        t_actorlogin = _get_author_login(t_actor)

                        if t_actorlogin != authorlogin:
                            closed_event_login = t_actorlogin

            relation[issue["number"]] = {"authorlogin": authorlogin, "comment_actors": comment_actors, "closed_event_login": closed_event_login}

        users_index = dict()
        for index, user in enumerate(users):
            users_index[user] = index

        return users_index, relation

users, relation = IssuesGraph._get_all_users()

print(users)

matrix_graph = AdjacencyMatrixGraph(len(users), list(users))

for _, rel in relation.items():
    v = users[rel["authorlogin"]]
    
    """for c_actor in rel["comment_actors"]:
        u = users[c_actor], 
        matrix_graph.addEdge(u, v)
        matrix_graph.setEdgeWeight(u, v, ISSUE_COMMENT_WEIGHT)"""

    if rel["closed_event_login"] != "":
        u_t = users[rel["closed_event_login"]]
        matrix_graph.addEdge(u_t, v)
        matrix_graph.setEdgeWeight(u_t, v, ISSUE_CLOSED_EVENT_WEIGHT)

matrix_graph.exportToGEPHI("gephi")