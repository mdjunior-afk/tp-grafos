from abc import ABC, abstractmethod

from pathlib import Path

from pathlib import Path
from xml.sax.saxutils import quoteattr

SRC_DIR = Path(__file__).resolve().parent.parent
GEPHI_DIR = SRC_DIR / "gephis"

class AbstractGraph(ABC):
    def __init__(self, n_vertex):
        self._nvertex = n_vertex

        self._edgecount = 0

    """Código gerado por IA (Claude)"""
    @abstractmethod
    def _iterEdges(self):
        """Gera (u, v, peso) para cada aresta existente."""
        pass

    """Código gerado por IA (Claude)"""
    def exportToGEPHI(self, path: str, labels=None, node_attrs=None) -> None:
        path = Path(path)
        if path.suffix != ".gexf":
            path = path.with_name(path.name + ".gexf")
        if str(path.parent) == ".":
            path = Path("gephi") / path          # pasta padrão
        path.parent.mkdir(parents=True, exist_ok=True)

        n = self.getVertexCount()
        labels = labels if labels is not None else getattr(self, "_labels", None)
        node_attrs = node_attrs or {}
        for nome, valores in node_attrs.items():
            if len(valores) != n:
                raise ValueError(f"atributo '{nome}' deve ter {n} valores")

        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<gexf xmlns="http://gexf.net/1.3" version="1.3">',
               '  <graph defaultedgetype="directed" mode="static">']

        if node_attrs:
            out.append('    <attributes class="node">')
            for j, nome in enumerate(node_attrs):
                out.append(f'      <attribute id="{j}" title={quoteattr(nome)} type="double"/>')
            out.append('    </attributes>')

        out.append('    <nodes>')
        for i in range(n):
            label = labels[i] if labels else str(i)
            if node_attrs:
                out.append(f'      <node id="{i}" label={quoteattr(str(label))}>')
                out.append('        <attvalues>')
                for j, valores in enumerate(node_attrs.values()):
                    if valores[i] is not None:
                        out.append(f'          <attvalue for="{j}" value="{float(valores[i])}"/>')

                out.append('        </attvalues>')
                out.append('      </node>')
            else:
                out.append(f'      <node id="{i}" label={quoteattr(str(label))}/>')
        out.append('    </nodes>')

        out.append('    <edges>')
        for eid, (u, v, w) in enumerate(self._iterEdges()):
            out.append(f'      <edge id="{eid}" source="{u}" target="{v}" weight="{float(w)}"/>')
        out.append('    </edges>')

        out += ['  </graph>', '</gexf>']
        path.write_text("\n".join(out), encoding="utf-8")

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

        return self.getEdgeCount() == ((n * (n - 1)))
