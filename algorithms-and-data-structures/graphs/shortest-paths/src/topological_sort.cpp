#include "topological_sort.h"
#include <algorithm>
#include <stdexcept>

namespace {

void check_directed(const Graph &graph) {
    if (!graph.directed())
        throw std::invalid_argument("a topological sort needs a directed graph, and this one is undirected");
}

// A cycle among the vertices that still have edges coming in. Each of them has one from another of them, or
// it would be free, so the way back never ends.
Path cycle_among(const Graph &graph, const std::vector<int> &edges_in) {
    std::vector<int> previous_edge(graph.vertex_count(), -1);
    int last = -1;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
        if (edges_in[vertex] == 0)
            continue;
        last = vertex;
        for (const Arc &arc : graph.arcs_from(vertex))
            previous_edge[arc.to] = arc.edge;
    }
    return cycle_behind(graph, previous_edge, last);
}

} // namespace

TopologicalOrder sort_by_kahn(const Graph &graph, const SortObserver &observer) {
    check_directed(graph);
    std::vector<int> edges_in(graph.vertex_count(), 0);
    for (const Edge &edge : graph.edges())
        edges_in[edge.to]++;

    // The queue and the order are one vector: what was taken is before `next`, and what waits is after it.
    TopologicalOrder result;
    std::vector<int> &order = result.order;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        if (edges_in[vertex] == 0)
            order.push_back(vertex);
    for (std::size_t next = 0; next < order.size(); next++) {
        int vertex = order[next];
        for (const Arc &arc : graph.arcs_from(vertex))
            if (--edges_in[arc.to] == 0)
                order.push_back(arc.to);
        if (observer)
            observer({SortStep::Kind::take, vertex, {order.begin() + next + 1, order.end()}});
    }

    if (static_cast<int>(order.size()) < graph.vertex_count()) {
        result.cycle = cycle_among(graph, edges_in);
        order.clear();
    }
    return result;
}

TopologicalOrder sort_by_depth_first_search(const Graph &graph, const SortObserver &observer) {
    check_directed(graph);
    enum class State { not_seen, on_the_path, done };
    std::vector<State> state(graph.vertex_count(), State::not_seen);
    std::vector<std::size_t> next_arc(graph.vertex_count(), 0);
    Path path; // from the root of the search to the vertex where it is
    TopologicalOrder result;

    auto enter = [&](int vertex) {
        state[vertex] = State::on_the_path;
        path.vertices.push_back(vertex);
        if (observer)
            observer({SortStep::Kind::enter, vertex, path.vertices});
    };

    for (int root = 0; root < graph.vertex_count(); root++) {
        if (state[root] != State::not_seen)
            continue;
        enter(root);
        while (!path.vertices.empty()) {
            int vertex = path.vertices.back();
            if (next_arc[vertex] < graph.arcs_from(vertex).size()) {
                const Arc &arc = graph.arcs_from(vertex)[next_arc[vertex]++];
                if (state[arc.to] == State::on_the_path) {
                    // The edge goes back to a vertex of the path: from there on, the path is a cycle.
                    auto first = std::find(path.vertices.begin(), path.vertices.end(), arc.to);
                    result.cycle.vertices.assign(first, path.vertices.end());
                    result.cycle.vertices.push_back(arc.to);
                    result.cycle.edges.assign(path.edges.begin() + (first - path.vertices.begin()),
                                              path.edges.end());
                    result.cycle.edges.push_back(arc.edge);
                    result.order.clear();
                    return result;
                }
                if (state[arc.to] == State::not_seen) {
                    path.edges.push_back(arc.edge);
                    enter(arc.to);
                }
            } else {
                state[vertex] = State::done;
                result.order.push_back(vertex);
                path.vertices.pop_back();
                if (!path.edges.empty())
                    path.edges.pop_back();
                if (observer)
                    observer({SortStep::Kind::leave, vertex, path.vertices});
            }
        }
    }
    // What the search finished first has nothing after it.
    std::reverse(result.order.begin(), result.order.end());
    return result;
}
