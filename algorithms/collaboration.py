import numpy as np

class CoefficientClustering:
    def __init__(self, matrix):
        self.graph = None

        self.non_directional_graph(matrix)
        self.neighboor_count()
        self.global_coefficient()

    def non_directional_graph(self, graph_array: list):
        for i in range(len(graph_array)):
            for j in range(len(graph_array)):
                if graph_array[i][j] != 0:
                    graph_array[i][j] = 1
                    graph_array[j][i] = 1

        self.graph = graph_array

    def neighboor_count(self):
        self.graph = np.array(self.graph)

        neighbours = self.graph.sum(axis=1)

        self.graph = np.insert(self.graph, 0, neighbours, axis=1)

    def local_coefficient(self, k):
        neighbours = self.graph[k, 0]

        #print(k, neighbours)

        if neighbours < 2:
            return 0

        edges = 0
        for i_index, i in enumerate(self.graph[k, 1:]):
            if i == 0: continue

            #print("i:", i_index)

            for j_index, j in enumerate(self.graph[k, 1:]):
                if j == 0: continue

                #print("j:", j_index)

                if j == 1 and i_index < j_index:
                    if self.graph[i_index, j_index + 1] == 1:
                        edges += 1

        return (edges / (neighbours * (neighbours - 1) / 2)).round(2)

    def density(self):
        n = self.graph.shape[0]

        e = 0
        for i in range(n):
            for j in range(n):
                if i <= j: continue

                if self.graph[i, j] == 1:
                    e += 1

        return 2*e / (n*(n-1))

    def global_coefficient(self):
        sum = 0

        for index in range(self.graph.shape[0]):
            l_coefficient = self.local_coefficient(index)
            print(f"Vértice: {index}, Coeficiente de Agrupamento: {l_coefficient}")

            sum += l_coefficient

        print("Coeficiente Global:", (sum / self.graph.shape[0]).round(2), "Densidade", self.density())

class PageRank:
    def __init__(self):
        pass