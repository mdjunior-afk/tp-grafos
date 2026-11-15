from abc import ABC, abstractmethod

from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent
GEPHI_DIR = SRC_DIR / "gephis"

class AbstractGraph(ABC):
    def __init__(self, n_vertex):
        self._nvertex = n_vertex

        self._edgecount = 0

    def getVertexCount(self) -> int:
        return self._nvertex

    @abstractmethod
    def getEdgeCount(self) -> int:
        return self._edgecount

    @abstractmethod
    def hasEdge(self, u: int, v: int) -> bool:
        pass

    @abstractmethod
    def addEdge(self, u: int, v: int) -> None:
        pass

    @abstractmethod
    def removeEdge(self, u: int, v: int) -> None:
        pass

    @abstractmethod
    def isSuccessor(self, u: int, v: int) -> bool:
        return self.hasEdge(u, v)

    @abstractmethod
    def isPredecessor(self, u: int, v: int) -> bool:
        return self.hasEdge(u, v)

    @abstractmethod
    def isDivergent(self, u1: int, v1: int, u2: int, v2: int) -> bool:
        return self.hasEdge(u1, v1) and self.hasEdge(u2, v2) and (u1 == u2)

    @abstractmethod
    def isConvergent(self, u1: int, v1: int, u2: int, v2: int) -> bool:
        return self.hasEdge(u1, v1) and self.hasEdge(u2, v2) and (v1 == v2)

    @abstractmethod
    def isIncident(self, u: int, v: int, x: int) -> bool:
        return self.hasEdge(u, v) and (x == u or x == v)

    @abstractmethod
    def getVertexInDegree(self, u: int) -> int:
        pass

    @abstractmethod
    def getVertexOutDegree(self, u: int) -> int:
        pass

    @abstractmethod
    def setVertexWeight(self, v: int, w: float) -> None:
        pass

    @abstractmethod
    def getVertexWeight(self, v: int) -> float:
        pass

    @abstractmethod
    def setEdgeWeight(self, u: int, v: int, w: float) -> None:
        pass

    @abstractmethod
    def getEdgeWeight(self, u: int, v: int) -> float:
        pass

    @abstractmethod
    def isConnected(self) -> bool:
        pass

    @abstractmethod
    def isEmptyGraph(self) -> bool:
        return True if self.getEdgeCount() == 0 else False

    @abstractmethod
    def isCompleteGraph(self) -> bool:
        n = self.getVertexCount()

        return self.getEdgeCount() == ((n * (n - 1)) / 2)

    @abstractmethod
    def exportToGEPHI(self, path: str) -> None:
        pass
