from graphs.AdjacencyMatrixGraph import AdjacencyMatrixGraph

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
            pr_author = self._get_author_login(pr["author"])

            if pr["mergedBy"]:
                mergedby_actor = self._get_author_login(pr["mergedBy"])

                users.add(mergedby_actor)

            reviews_nodes = pr["reviews"]["nodes"]
            reviews_authors : set = set()

            if reviews_nodes:
                for review in reviews_nodes:
                    review_author = review["author"]

                    if review_author["__typename"] == "User":
                        review_author = self._get_author_login(review_author)

                        if review_author != pr_author:
                            users.add(review_author)

                            reviews_authors.add(review_author)

            self.review_prs_relation[pr["number"]] = {"authorlogin": pr_author, "mergedBy": mergedby_actor, "reviews_authors": reviews_authors}

        users_index = dict()
        for index, user in enumerate(users, start=len(self.users)):
            users_index[user] = index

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
            users_index[user] = index

        self.users.update(users_index)

ISSUE_COMMENT_WEIGHT = 2
CLOSED_ISSUE_WEIGHT = 3

metadata = Metadata()

def create_comment_graph():
    comment_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))

    for rel in metadata.comments_relation.values():
        v = metadata.users[rel["authorlogin"]] # pega o indice do usuario que criou a issue ou pr

        for c_author in rel["comment_authors"]:
            u = metadata.users[c_author] # pega o indice do usuario que comentou

            comment_graph.addEdge(u, v)
            comment_graph.setEdgeWeight(u, v, ISSUE_COMMENT_WEIGHT)

    comment_graph.exportToGEPHI("comment_graph")

def create_closed_issue_graph():
    closed_issue_graph = AdjacencyMatrixGraph(len(metadata.users), list(metadata.users))

    for rel in metadata.closed_issue_relation.values():
        v = metadata.users[rel["authorlogin"]] # pega o indice do usuario que criou a issue ou pr

        if rel["closed_event_login"] != "":
            u = metadata.users[rel["closed_event_login"]]
            closed_issue_graph.addEdge(u, v)
            closed_issue_graph.setEdgeWeight(u, v, CLOSED_ISSUE_WEIGHT)

    closed_issue_graph.exportToGEPHI("raw_closed_issue_graph")

def create_review_graph():
    print(metadata.review_prs_relation)

create_review_graph()