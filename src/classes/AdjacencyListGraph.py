from src.classes.AbstractGraph import AbstractGraph

import numpy as np
import networkx as nx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GEPHI_DIR = BASE_DIR / "gephis"

class Node:
    def __init__(self, index):
        self.index: int = index

        self.weight: float = 0.0

        self.edge_weights: list[float] = []
        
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
        return [i.index for i in self._list[v].sucessors]

    def showAdjacencyList(self):
        for i in range(self.n_vertex):
            current_node = self._list[i]
            print(f"{current_node.index} -> ", self._getIndexList(current_node.index))

    def getEdgeCount(self):
        return self._edge_count

    def hasEdge(self, u, v):
        return True if v in self._getIndexList(u) else False

    def addEdge(self, u, v):
        self._list[u].sucessors.append(self._list[v])
        self._list[v].predecessors.append(self._list[u])

        # add edge weight
        self._list[u].edge_weights.append(1)

        # update edge count
        self._edge_count += 1

    def removeEdge(self, u, v):
        node = self._list[u]
        for index, i in enumerate(self._getIndexList(u)):
            if i == v:
                node.sucessors.pop(index)
                node.edge_weights.pop(index)

        self._edge_count -= 1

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

        for index, i in enumerate(self._getIndexList(u)):
            if i == v:
                return node.edge_weights[index]

    def setEdgeWeight(self, u, v, w):
        if u < len(self._list):
            node = self._list[u]

            for index, i in enumerate(self._getIndexList(u)):
                if i == v:
                    node.edge_weights[index] = w

    def isConnected(self):
        vertex_pairs = set()

        for v in self._list:
            if v.sucessors:
                vertex_pairs.add(v)

                for s in v.sucessors:
                    vertex_pairs.add(s)

        if vertex_pairs == set(self._list):
            return True

        return False

    def isEmptyGraph(self):
        for v in self._list:
            if len(v.sucessors) != 0:
                return False

        return True

    def isCompleteGraph(self):
        for v in self._list:
            for i in range(0, len(self._list)):
                if v != self._list[i]:
                    if self._list[i] not in v.sucessors:
                        return False

        return True

    def exportToGEPHI(self, path):
        edges = [(n.index, s.index) for n in self._list for s in n.sucessors]

        G = nx.from_edgelist(edgelist=edges, create_using=nx.DiGraph)

        nx.write_gexf(G, path)