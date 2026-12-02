#include "random_graph.h"

namespace {

Graph named_by_number(bool directed, int vertices) {
    Graph graph(directed);
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_vertex(std::to_string(vertex));
    return graph;
}

} // namespace

Graph random_graph(std::mt19937_64 &random, bool directed, int vertices, int edges, WeightRange weights) {
    Graph graph = named_by_number(directed, vertices);
    std::uniform_int_distribution<int> any_vertex(0, vertices - 1);
    std::uniform_int_distribution<Weight> any_weight(weights.smallest, weights.largest);
    for (int edge = 0; edge < edges; edge++) {
        int from = any_vertex(random), to = any_vertex(random);
        graph.add_edge(from, to, any_weight(random));
    }
    return graph;
}

Graph random_dense_graph(std::mt19937_64 &random, int vertices, WeightRange weights) {
    Graph graph = named_by_number(true, vertices);
    std::bernoulli_distribution heads(0.5);
    std::uniform_int_distribution<Weight> any_weight(weights.smallest, weights.largest);
    for (int from = 0; from < vertices; from++)
        for (int to = 0; to < vertices; to++)
            if (from != to && heads(random))
                graph.add_edge(from, to, any_weight(random));
    return graph;
}
