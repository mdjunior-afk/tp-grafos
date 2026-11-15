import pytest

from graphs.AdjacencyListGraph import AdjacencyListGraph
from graphs.AdjacencyMatrixGraph import AdjacencyMatrixGraph

@pytest.fixture(params=[AdjacencyListGraph, AdjacencyMatrixGraph])
def g(request):
    return request.param(4)

@pytest.fixture(params=[AdjacencyListGraph, AdjacencyMatrixGraph])
def g0(request):
    return request.param(1)

def test_quantidade_vertice(g):
    assert g.getVertexCount() == 4

def test_aresta_nao_existente(g):
    assert g.hasEdge(0, 1) is False

def test_adicionar_arestas_no_grafo(g):
    g.addEdge(0, 3)
    assert g.hasEdge(0, 3) is True

def test_add_aresta_ja_existente(g):
    g.addEdge(0, 3)
    g.addEdge(0, 3)
    assert g.getEdgeCount() == 1

def test_remove_aresta_nao_existente(g):
    g.addEdge(0, 3)
    g.removeEdge(0, 1)
    assert g.getEdgeCount() == 1

def test_adiciona_aresta_inversa(g):
    g.addEdge(0, 3)
    assert g.hasEdge(3, 0) is False

def test_vertice_nao_existe(g):
    with pytest.raises(IndexError):
        g.addEdge(0, 99)

def test_aresta_loop(g):
    with pytest.raises(ValueError):
        g.addEdge(2, 2)
    
    assert g.hasEdge(2, 2) is False

def test_contagem_arestas(g):
    g.addEdge(2, 3)
    g.addEdge(0, 1)
    g.addEdge(0, 2)
    g.addEdge(0, 2)
    assert (g.getEdgeCount() == 3) is True
    g.removeEdge(0, 2)
    assert g.hasEdge(0, 2) is False
    assert (g.getEdgeCount() == 2) is True

def test_peso_arestas(g):
    g.addEdge(0, 1)
    g.addEdge(0, 3)
    g.setEdgeWeight(0, 3, 40)
    assert (g.getEdgeWeight(0, 1) == 1) is True
    g.setEdgeWeight(0, 1, 5)
    assert (g.getEdgeWeight(0, 3) == 40) is True
    assert (g.getEdgeWeight(0, 1) == 5) is True

def test_alterar_peso_aresta_inexistente_nao_cria_aresta(g):
    g.addEdge(0, 2)
    g.addEdge(0, 1)
    g.setEdgeWeight(1, 0, 10)
    assert g.hasEdge(1, 0) is False

def test_conexo(g):
    g.addEdge(0, 1)
    g.addEdge(1, 2)
    g.addEdge(3, 2)
    assert g.isConnected() is True

def test_conexo_em_um_vertice(g0):
    assert g0.isConnected() is True

def test_e_sucessor(g):
    g.addEdge(0, 1)
    g.addEdge(0, 3)
    assert g.isSuccessor(0, 2) is False
    assert g.isSuccessor(0, 3) is True

def test_e_predecessor(g):
    g.addEdge(0, 1)
    g.addEdge(0, 3)
    assert g.isPredecessor(0, 3) is True

def test_e_divergente_em_aresta_inexistente(g):
    g.addEdge(0, 1)
    g.addEdge(1, 0)
    assert g.isDivergent(0, 1, 2, 0) is False

def test_e_convergente_em_aresta_inexistente(g):
    g.addEdge(0, 1)
    g.addEdge(1, 0)
    assert g.isDivergent(0, 1, 2, 0) is False

def test_grau_de_entrada(g):
    g.addEdge(0, 1)
    g.addEdge(2, 1)
    g.addEdge(3, 2)
    g.addEdge(3, 1)
    assert (g.getVertexInDegree(1) == 3) is True
    assert (g.getVertexInDegree(2) == 0) is False

def test_grau_de_saida(g):
    g.addEdge(0, 1)
    g.addEdge(2, 1)
    g.addEdge(3, 2)
    g.addEdge(3, 1)
    assert (g.getVertexOutDegree(1) == 0) is True
    assert (g.getVertexOutDegree(3) == 2) is True
    assert (g.getVertexOutDegree(2) == 2) is False

def test_peso_vertice(g):
    assert g.getVertexWeight(0) == 0
    g.setVertexWeight(0, 10)
    assert g.getVertexWeight(0) == 10
