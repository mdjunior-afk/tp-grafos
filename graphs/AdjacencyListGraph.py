from graphs.AbstractGraph import *

import networkx as nx

class Vertex:
    def __init__(self, index) -> None:
        self.index: int = index
        self.weight: float = 0.0

        self.edge_weights: list[float] = []
        self.sucessors: list[Vertex] = []
        self.predecessors: list[Vertex] = []

class AdjacencyListGraph(AbstractGraph):
    def __init__(self, n_vertex: int) -> None:
        super().__init__(n_vertex)

        self._vertices: list[Vertex] = []

        self._initGraph()

    def _initGraph(self):
        # inicia a lista de vértices do grafo
        self._vertices = [Vertex(i) for i in range(self.getVertexCount())]

    def _getSucessorsIndex(self, u: int):
        return [i.index for i in self._vertices[u].sucessors]

    def _validation(self, u: int, v: int = None) -> None:
        vertex_count = self.getVertexCount() - 1

        if u == v:
            raise IndexError("Vértice inválido: não é possível adicionar loops")

        # verifica se os valores de u e v são válidos (< n)
        if v is None:
            if u <= vertex_count:
                return
        else:
            if u <= vertex_count and v <= vertex_count:
                return

        raise IndexError("Vértice inválido: verifique os valores de u e v")

    def showAdjacencyList(self):
        for i in range(self.getVertexCount()):
            current_vertex: Vertex = self._vertices[i]
            print(f"{current_vertex.index} -> ", current_vertex.sucessors)

    def addEdge(self, u, v):
        self._validation(u, v)

        if not self.hasEdge(u, v):
            # atualiza a lista de sucessores e predecessores
            self._vertices[u].sucessors.append(self._vertices[v])
            self._vertices[v].predecessors.append(self._vertices[u])

            # adiciona o peso da aresta (u,v)
            self._vertices[u].edge_weights.append(0)

            # atualiza a quantidade de arestas do grafo
            self._edgecount += 1

    def removeEdge(self, u, v):
        self._validation(u, v)

        if self.hasEdge(u, v):
            vertex = self._vertices[u]

            sucessors_index = self._getSucessorsIndex(u)
            for i, s_index in enumerate(sucessors_index):
                # encontra o vertice com index v
                if v == s_index:
                    vertex.sucessors.pop(i) # remove v dos sucessores de u
                    self._vertices[v].predecessors.pop(u) # remove u dos predecessores de v

                    vertex.edge_weights.pop(i) # remove o peso da aresta (u,v)

                    self._edgecount -= 1 # atualiza a quantidade de arestas do grafo
                
    def hasEdge(self, u, v):
        return True if v in self._getSucessorsIndex(u) else False

    def getEdgeCount(self):
        return super().getEdgeCount()

    def getEdgeWeight(self, u, v):
        self._validation(u, v)

        if self.hasEdge(u, v):
            vertex = self._vertices[u]

            for i, s_index in enumerate(self._getSucessorsIndex(u)):
                if v == s_index:
                    return vertex.edge_weights[i]

    def setEdgeWeight(self, u, v, w):
        self._validation(u, v)

        if self.hasEdge(u, v):
            vertex = self._vertices[u]

            for i, s_index in enumerate(self._getSucessorsIndex(u)):
                if v == s_index:
                    vertex.edge_weights[i] = w

    def getVertexCount(self):
        return super().getVertexCount()

    def getVertexInDegree(self, u):
        self._validation(u)

        return len(self._vertices[u].predecessors)

    def getVertexOutDegree(self, u):
        self._validation(u)

        return len(self._vertices[u].sucessors)

    def getVertexWeight(self, v):
        self._validation(v)

        return self._vertices[v].weight

    def setVertexWeight(self, v, w):
        self._validation(v)

        self._vertices[v].weight = w

    def isSucessor(self, u, v):
        return True if self._vertices[v] in self._vertices[u].sucessors else False

    def isPredecessor(self, u, v):
        return True if self._vertices[u] in self._vertices[v].predecessors else False

    def isDivergent(self, u1, v1, u2, v2):
        if self.hasEdge(u1, v1) and self.hasEdge(u2, v2):
            if u1 == u2:
                return True

        return False

    def isConvergent(self, u1, v1, u2, v2):
        if self.hasEdge(u1, v1) and self.hasEdge(u2, v2):
            if v1 == v2:
                return True

        return False

    def isIncident(self, u, v, x):
        return self.hasEdge(u, v) and (x == u or x == v)

    def isConnected(self):
        vertex_pairs = set()

        for v in self._vertices:
            if v.sucessors:
                vertex_pairs.add(v)

                for s in v.sucessors:
                    vertex_pairs.add(s)

        if vertex_pairs == set(self._vertices):
            return True

        return False

    def isEmptyGraph(self):
        return self.getEdgeCount() == 0

    def isCompleteGraph(self):
        vertex_count = self.getVertexCount()

        return self.getEdgeCount() == ((vertex_count * (vertex_count - 1)) / 2)

    def exportToGEPHI(self, path):
        edges = [(n.index, s.index) for n in self._list for s in n.sucessors]

        G = nx.from_edgelist(edgelist=edges, create_using=nx.DiGraph)

        path = Path(path)

        if path.exists():
            nx.write_gexf(G, path / "adjacency_list_graph.gefx")

graph = AdjacencyListGraph(3)
graph.showAdjacencyList()