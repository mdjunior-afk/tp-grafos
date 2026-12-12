from graphs.AbstractGraph import *

class AdjacencyMatrixGraph(AbstractGraph):
    def __init__(self, n_vertex: int, labels: list[str] = None) -> None:
        super().__init__(n_vertex)

        self._vertexweight: list[float] = []
        self._edges = []
        self._labels: list[str] = []

        self._initGraph()

        if labels is not None:
            if len(labels) != n_vertex:
                raise ValueError("labels deve ter um rótulo por vértice")
            self._labels = [str(l) for l in labels]

    def _initGraph(self):
        n = self.getVertexCount()

        self._edges = [[0] * n for _ in range(n)]

        self._vertexweight = [0] * n

        self._labels = [str(i) for i in range(n)]  # rótulo padrão = índice 

    def _validation(self, u: int, v: int = None) -> None:
        n = self.getVertexCount()
        if not (0 <= u < n) or (v is not None and not (0 <= v < n)):
            raise IndexError("Vértice inválido: verifique os valores de u e v")

    def getMatrix(self):
        return self._edges.copy()

    def showAdjacencyMatrix(self):
        n = self.getVertexCount()
        # header
        header = [i for i in range(n)]

        print(" ", header)
        for i in range(n):
            print(i, self._edges[i])

        print()

    def getVertexCount(self):
        return super().getVertexCount()

    def getEdgeCount(self):
        return super().getEdgeCount()

    def hasEdge(self, u, v):
        self._validation(u, v)

        return True if self._edges[u][v] != 0 else False

    def addEdge(self, u, v):
        self._validation(u, v)

        if u == v:
            raise ValueError("Não é possível adicionar loops")

        if not self.hasEdge(u, v):
            self._edges[u][v] = 1
            self._edgecount += 1

    def removeEdge(self, u, v):
        self._validation(u, v)

        if self.hasEdge(u, v):
            self._edges[u][v] = 0
            self._edgecount -= 1

    def isSuccessor(self, u, v):
        return super().isSuccessor(u, v)

    def isPredecessor(self, u, v):
        return super().isPredecessor(u, v)

    def isDivergent(self, u1, v1, u2, v2):
        return super().isDivergent(u1, v1, u2, v2)

    def isConvergent(self, u1, v1, u2, v2):
        return super().isConvergent(u1, v1, u2, v2)

    def isIncident(self, u, v, x):
        return super().isIncident(u, v, x)

    def getVertexInDegree(self, u):
        indegree_count = 0

        n = self.getVertexCount()
        for i in range(n):
            for j in range(n):
                if j != u:
                    continue

                if self.hasEdge(i, j):
                    indegree_count += 1

        return indegree_count

    def getVertexOutDegree(self, u):
        outdegree_count = 0

        self.showAdjacencyMatrix()

        n = self.getVertexCount()
        for i in range(n):
            for j in range(n):
                if i != u:
                    continue

                if self.hasEdge(i, j):
                    outdegree_count += 1

        return outdegree_count

    def setVertexWeight(self, v, w):
        self._validation(v)

        self._vertexweight[v] = w

    def getVertexWeight(self, v):
        self._validation(v)

        return self._vertexweight[v]

    def setEdgeWeight(self, u, v, w):
        self._validation(u, v)

        if w == 0:
            raise Exception("Não é possível deixar o peso da aresta como 0 (0 = não possui aresta)")

        if self.hasEdge(u, v):
            self._edges[u][v] = w

    def getEdgeWeight(self, u, v):
        self._validation(u, v)

        if self.hasEdge(u, v):
            return self._edges[u][v]

    def isConnected(self): # modificar isos
        n = self.getVertexCount()
        if n == 0:
            return True

        visited = {0}
        stack = [0]

        while stack:
            u = stack.pop()
            for v in range(n):
                if v not in visited and (self.hasEdge(u, v) or self.hasEdge(v, u)):
                    visited.add(v)
                    stack.append(v)

        return len(visited) == n

    def isEmptyGraph(self):
        return super().isEmptyGraph()

    def isCompleteGraph(self):
        return super().isCompleteGraph()

    # --- rótulos ---
    def setVertexLabel(self, v, label):
        self._validation(v)

        self._labels[v] = str(label)

    def getVertexLabel(self, v):
        self._validation(v)

        return self._labels[v]

    def getVertexByLabel(self, label):
        """Retorna o índice do vértice com esse rótulo (ou None)."""
        try:
            return self._labels.index(str(label))
        except ValueError:
            return None

    def _iterEdges(self):
        for u, linha in enumerate(self._edges):
            for v, w in enumerate(linha):
                if w != 0:
                    yield u, v, w