#include "path.h"
#include <algorithm>

Weight Path::cost(const Graph &graph) const {
    Weight sum = 0;
    for (int edge : edges)
        sum += graph.edges()[edge].weight;
    return sum;
}

Path cycle_behind(const Graph &graph, const std::vector<int> &previous_edge, int vertex) {
    // After as many steps back as there are vertices, the walk is inside the cycle.
    for (int step = 0; step < graph.vertex_count(); step++)
        vertex = graph.other_end(previous_edge[vertex], vertex);

    Path cycle;
    cycle.vertices.push_back(vertex);
    int current = vertex;
    do {
        cycle.edges.push_back(previous_edge[current]);
        current = graph.other_end(previous_edge[current], current);
        cycle.vertices.push_back(current);
    } while (current != vertex);
    std::reverse(cycle.vertices.begin(), cycle.vertices.end());
    std::reverse(cycle.edges.begin(), cycle.edges.end());
    return cycle;
}
