from AbstractGraph import AbstractGraph

import numpy as np
import networkx as nx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GEPHI_DIR = BASE_DIR / "gephis"

class Node:
    def __init__(self, index):
        self.index: int = index

        self.weight: float = 0.0
        
        self.sucessors: list[Node] = []
        self.predecessors: list[Node] = []

class AdjacencyListGraph(AbstractGraph):
    def __init__(self, n_vertex: int):
        super().__init__(n_vertex)

        self._list: list[Node] = []
        
        self._initGraph()

    def _initGraph(self):
        for i in range(self.n_vertex):
            self._list.append(Node(i))

    def _getIndexList(self, v: int):
        return [i["s"].index for i in self._list[v].sucessors]

    def showAdjacencyList(self):
        for i in range(self.n_vertex):
            current_node = self._list[i]
            print(f"{current_node.index} -> ", self._getIndexList(current_node.index))

    def getEdgeCount(self):
        edge_count = 0

        for i in range(self.n_vertex):
            edge_count += len(self._list[i].sucessors)

        return edge_count

    def hasEdge(self, u, v):
        return True if v in self._getIndexList(u) else False

    def addEdge(self, u, v):
        self._list[u].sucessors.append({"s": self._list[v], "w": 0})
        self._list[v].predecessors.append(self._list[u])

    def removeEdge(self, u, v):
        node = self._list[u]
        for index, i in enumerate(self._getIndexList(u)):
            if i == v:
                node.sucessors.pop(index)

    def isSucessor(self, u, v): # corrigir isso
        return True if v in self._getIndexList(u) else False

    def isPredecessor(self, u, v):
        return True if v in self._getIndexList(u) else False

    def getVertexInDegree(self, u):
        return len(self._list[u].predecessors)

    def getVertexOutDegree(self, u):
        return len(self._list[u].sucessors)

    def getVertexWeight(self, v):
        return self._list[v].weight

    def setVertexWeight(self, v, w):
        node = self._list[v]

        if node.weight != w:
            self._list[v].weight = w

    def getEdgeWeight(self, u, v):
        node = self._list[u]

        for c_node in node.sucessors:
            if c_node["s"] == v:
                return c_node["w"]

    def setEdgeWeight(self, u, v, w):
        pass

    def isConnected(self):
        pass

    def isEmptyGraph(self):
        pass

    def isCompleteGraph(self):
        pass

    def exportToGEPHI(self, path):
        pass

graph = AdjacencyListGraph(5)
graph.addEdge(0, 2)
graph.addEdge(0, 4)
graph.addEdge(4, 1)
graph.showAdjacencyList()

# has edge
print(graph.hasEdge(0, 4))
print(graph.hasEdge(1, 0))

graph.removeEdge(4, 1)
graph.showAdjacencyList()

# sucessors and predecessors
print(graph.getVertexInDegree(2))
print(graph.getVertexOutDegree(0))

# vertex weight
print(graph.getVertexWeight(0))
graph.setVertexWeight(0, 10.0)
print(graph.getVertexWeight(0))