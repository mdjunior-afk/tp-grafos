from AbstractGraph import AbstractGraph

import numpy as np
import networkx as nx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GEPHI_DIR = BASE_DIR / "gephis"

class AdjacencyMatrixGraph(AbstractGraph):
    def __init__(self, n_vertex: int):
        super().__init__(n_vertex)

        self._vertexweight = []
        self._matrix = []
        
        self._initGraph()

    def _initGraph(self):
        # cria a matrix de adjacência
        for i in range(self.n_vertex):
            self._matrix.append([0] * self.n_vertex)

        # cria o vetor de pesos
        self._vertexweight = [0.0] * self.n_vertex

    def showAdjacencyMatrix(self):
        # header
        header = [i for i in range(self.n_vertex)]

        print(" ", header)
        for i in range(self.n_vertex):
            print(i, self._matrix[i])

        print()

    def getEdgeCount(self):
        edge_count = 0

        for i in range(self.n_vertex):
            for j in range(self.n_vertex):
                if i == j: # diagonal
                    continue

                if self._matrix[i][j] != 0:
                    edge_count += 1

        return edge_count

    def hasEdge(self, u, v):
        return True if self._matrix[u][v] != 0 else False

    def addEdge(self, u, v):
        if u == v: # não é admitido loops
            return

        if self._matrix[u][v] == 0:
            self._matrix[u][v] = 1

    def removeEdge(self, u, v):
        if u == v: # não é admitido loops
            return

        if self._matrix[u][v] != 0: # se não existir uma aresta entre u e v
            self._matrix[u][v] = 0
            self._matrix[v][u] = 0

    def isSucessor(self, u, v): # corrigir isso
        return True if self._matrix[u][v] != 0 else False

    def isPredecessor(self, u, v):
        return True if self._matrix[u][v] != 0 else False

    def getVertexInDegree(self, u):
        indegree_count = 0

        for i in range(self.n_vertex):
            for j in range(self.n_vertex):
                if j != u:
                    continue

                if self._matrix[i][j] != 0:
                    indegree_count += 1

        return indegree_count

    def getVertexOutDegree(self, u):
        outdegree_count = 0

        for i in range(self.n_vertex):
            for j in range(self.n_vertex):
                if i != u:
                    continue

                if self._matrix[i][j] != 0:
                    outdegree_count += 1

        return outdegree_count

    def getVertexWeight(self, v):
        return self._vertexweight[v]

    def setVertexWeight(self, v, w):
        if self._vertexweight[v] != w:
            self._vertexweight[v] = w

    def getEdgeWeight(self, u, v):
        if self._matrix[u][v] != 0:
            return self._matrix[u][v]

    def setEdgeWeight(self, u, v, w):
        if self._matrix[u][v] != 0 and self._matrix[u][v] != w:
            self._matrix[u][v] = w

    def isConnected(self):
        nondirectional_matrix = []

        for i in range(self.n_vertex):
            nondirectional_matrix.append([0] * self.n_vertex)

            for j in range(self.n_vertex):
                if i == j:
                    continue

                nondirectional_matrix[i][j] = 1 if self._matrix[i][j] != 0 or self._matrix[j][i] != 0 else 0

                if nondirectional_matrix[i][j] == 0:
                    return False

        #for i in range(self.n_vertex):
            #print(i, nondirectional_matrix[i])

        return True

    def isEmptyGraph(self):
        for i in range(self.n_vertex):
            for j in range(self.n_vertex):
                if self._matrix[i][j] != 0:
                    return False

        return True

    def isCompleteGraph(self):
        for i in range(self.n_vertex):
            for j in range(self.n_vertex):
                if i == j:
                    continue

                if self._matrix[i][j] == 0 or self._matrix[j][i] == 0:
                    return False

        return True

    def exportToGEPHI(self, path):
        numpy_matrix = np.array(self._matrix)

        G = nx.from_numpy_array(numpy_matrix, create_using=nx.DiGraph)

        nx.write_gexf(G, path)

graph = AdjacencyMatrixGraph(5)
graph.showAdjacencyMatrix()

graph.addEdge(0, 1)
graph.addEdge(0, 3)
graph.addEdge(1, 0)
graph.addEdge(1, 4)
graph.addEdge(2, 3)
graph.addEdge(2, 1)
graph.addEdge(3, 2)
graph.addEdge(4, 1)

graph.showAdjacencyMatrix()

print("Conexo: ", graph.isConnected())
print("Completude: ", graph.isCompleteGraph())

graph.exportToGEPHI(GEPHI_DIR / "matrix_graph.gexf")