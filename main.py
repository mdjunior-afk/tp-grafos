from src.classes.AdjacencyListGraph import AdjacencyListGraph
from src.classes.AdjacencyMatrixGraph import AdjacencyMatrixGraph

graph = AdjacencyListGraph(3)
graph.addEdge(0, 1)
graph.addEdge(0, 2)
graph.addEdge(1, 0)
graph.addEdge(1, 2)
graph.addEdge(2, 0)
graph.addEdge(2, 1)

graph.showAdjacencyList()
print(graph.isCompleteGraph())
graph.removeEdge(0, 2)
graph.showAdjacencyList()
print(graph.isConnected())

graph.exportToGEPHI("list.gexf")

"""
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

graph.exportToGEPHI(GEPHI_DIR / "matrix_graph.gexf")"""