from graphs.AbstractGraph import *

import numpy as np
import networkx as nx
from pathlib import Path

class AdjacencyMatrixGraph(AbstractGraph):
    def __init__(self, n_vertex: int) -> None:
        super().__init__(n_vertex)

        self._vertexweight: list[float] = []
        self._edges = []

        self._initGraph()

    def _initGraph(self):
        vertex_count = self.getVertexCount()

        self._edges = [[0] * vertex_count] * vertex_count

        self._vertexweight = [0] * vertex_count

    def _validation(self, u: int, v: int = None) -> None:
        n = self.getVertexCount()
        if not (0 <= u < n) or (v is not None and not (0 <= v < n)):
            raise IndexError("Vértice inválido: verifique os valores de u e v")

    def showAdjacencyMatrix(self):
        vertex_count = self.getVertexCount()
        # header
        header = [i for i in range(vertex_count)]

        print(" ", header)
        for i in range(vertex_count):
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
        return super().removeEdge(u, v)

    def isSucessor(self, u, v):
        return super().isSucessor(u, v)

    def isPredecessor(self, u, v):
        return super().isPredecessor(u, v)

    def isDivergent(self, u1, v1, u2, v2):
        return super().isDivergent(u1, v1, u2, v2)

    def isConvergent(self, u1, v1, u2, v2):
        return super().isConvergent(u1, v1, u2, v2)

    def isIncident(self, u, v, x):
        return super().isIncident(u, v, x)

    def getVertexInDegree(self, u):
        return super().getVertexInDegree(u)

    def getVertexOutDegree(self, u):
        return super().getVertexOutDegree(u)

    def setVertexWeight(self, v, w):
        return super().setVertexWeight(v, w)

    def getVertexWeight(self, v):
        return super().getVertexWeight(v)

    def setEdgeWeight(self, u, v, w):
        return super().setEdgeWeight(u, v, w)

    def getEdgeWeight(self, u, v):
        return super().getEdgeWeight(u, v)

    def isConnected(self):
        return super().isConnected()

    def isEmptyGraph(self):
        return super().isEmptyGraph()

    def isCompleteGraph(self):
        return super().isCompleteGraph()

    def exportToGEPHI(self, path):
        return super().exportToGEPHI(path)

graph = AdjacencyMatrixGraph(4)
graph.showAdjacencyMatrix()