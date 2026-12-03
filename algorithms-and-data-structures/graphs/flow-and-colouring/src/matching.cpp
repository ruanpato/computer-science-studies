#include "matching.h"
#include "maximum_flow.h"
#include <stdexcept>
#include <string>

namespace {

// The odd cycle that an edge closes when its ends are on the same side: the way from each end back to the
// vertex where both ways meet. A breadth-first search gave both ends the same depth, so they go back in step.
Path odd_cycle_through(const Graph &graph, int edge, const std::vector<int> &previous_edge) {
    Path one{{graph.edges()[edge].from}, {}}, other{{graph.edges()[edge].to}, {edge}};
    while (one.vertices.back() != other.vertices.back())
        for (Path *way : {&one, &other}) {
            int vertex = way->vertices.back();
            way->edges.push_back(previous_edge[vertex]);
            way->vertices.push_back(graph.other_end(previous_edge[vertex], vertex));
        }
    one.vertices.insert(one.vertices.end(), other.vertices.rbegin() + 1, other.vertices.rend());
    one.edges.insert(one.edges.end(), other.edges.rbegin(), other.edges.rend());
    one.vertices.push_back(one.vertices.front());
    return one;
}

} // namespace

TwoSides two_sides(const Graph &graph) {
    int vertices = graph.vertex_count();
    std::vector<std::vector<int>> edges_of(vertices);
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        edges_of[edge.from].push_back(number);
        edges_of[edge.to].push_back(number);
    }

    std::vector<bool> left(vertices, false), reached(vertices, false);
    std::vector<int> previous_edge(vertices, -1), queue;
    for (int start = 0; start < vertices; start++) {
        if (reached[start])
            continue;
        reached[start] = left[start] = true;
        queue.assign(1, start);
        for (std::size_t next = 0; next < queue.size(); next++) {
            int vertex = queue[next];
            for (int edge : edges_of[vertex]) {
                int neighbour = graph.other_end(edge, vertex);
                if (!reached[neighbour]) {
                    reached[neighbour] = true;
                    left[neighbour] = !left[vertex];
                    previous_edge[neighbour] = edge;
                    queue.push_back(neighbour);
                } else if (left[neighbour] == left[vertex]) {
                    return {{}, odd_cycle_through(graph, edge, previous_edge)};
                }
            }
        }
    }
    return {left, {}};
}

Matching largest_matching(const Graph &graph, const std::vector<bool> &left) {
    int vertices = graph.vertex_count();
    if (static_cast<int>(left.size()) != vertices)
        throw std::invalid_argument("a matching needs the side of each vertex");

    // Each vertex of the left gets 1 from the source, and each one of the right gives 1 to the sink. The
    // edges between them have room for more than can come, so a minimum cut never goes through one of them.
    Graph network(true);
    for (int vertex = 0; vertex < vertices; vertex++)
        network.add_vertex(std::to_string(vertex));
    int source = network.add_vertex("source"), sink = network.add_vertex("sink");
    for (const Edge &edge : graph.edges()) {
        if (left[edge.from] == left[edge.to])
            throw std::invalid_argument("the edge from " + graph.name(edge.from) + " to " +
                                        graph.name(edge.to) + " does not go from one side to the other");
        network.add_edge(left[edge.from] ? edge.from : edge.to, left[edge.from] ? edge.to : edge.from,
                         vertices);
    }
    for (int vertex = 0; vertex < vertices; vertex++)
        network.add_edge(left[vertex] ? source : vertex, left[vertex] ? vertex : sink, 1);

    MaximumFlow flow = edmonds_karp(network, source, sink);
    Matching matching;
    for (int edge = 0; edge < graph.edge_count(); edge++)
        if (flow.flow[edge] > 0)
            matching.edges.push_back(edge);
    for (int edge : flow.cut)
        matching.cover.push_back(edge -
                                 graph.edge_count()); // the edge of a vertex comes after those of the graph
    return matching;
}
