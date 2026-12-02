#include "shortest_paths.h"
#include <algorithm>
#include <cstddef>
#include <new>
#include <stdbool.h>
#include <stdexcept>
#include <string>

extern "C" {
#include "../../../data-structures/heap/heap.h"
}

namespace {

void check_vertex(const Graph &graph, int vertex) {
    if (vertex < 0 || vertex >= graph.vertex_count())
        throw std::out_of_range("the vertex is not in the graph");
}

// A vertex that waits in the heap, with the cost that it had when it went in.
struct HeapEntry {
    Weight cost;
    int vertex;
};

// By cost, and then by number, so that a run always takes the vertices in the same order.
int compare_entries(const void *first, const void *second) {
    const auto &a = *static_cast<const HeapEntry *>(first);
    const auto &b = *static_cast<const HeapEntry *>(second);
    if (a.cost != b.cost)
        return a.cost < b.cost ? -1 : 1;
    return (a.vertex > b.vertex) - (a.vertex < b.vertex);
}

// Frees the heap when the search ends, also by an exception.
class VertexHeap {
  public:
    VertexHeap() {
        heap_init(&heap_, sizeof(HeapEntry), compare_entries);
    }
    ~VertexHeap() {
        heap_free(&heap_);
    }
    VertexHeap(const VertexHeap &) = delete;
    VertexHeap &operator=(const VertexHeap &) = delete;

    void insert(HeapEntry entry) {
        if (!heap_insert(&heap_, &entry))
            throw std::bad_alloc();
    }
    bool extract_min(HeapEntry &entry) {
        return heap_extract_min(&heap_, &entry);
    }

  private:
    heap_t heap_;
};

ShortestPaths only_the_start(const Graph &graph, int start) {
    check_vertex(graph, start);
    ShortestPaths paths;
    paths.start = start;
    paths.costs.assign(graph.vertex_count(), UNREACHABLE);
    paths.previous_edge.assign(graph.vertex_count(), -1);
    paths.costs[start] = 0;
    return paths;
}

// Every vertex that an UNBOUNDED vertex reaches is UNBOUNDED too.
void spread_unbounded(const Graph &graph, ShortestPaths &paths) {
    std::vector<int> pending;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        if (paths.costs[vertex] == UNBOUNDED)
            pending.push_back(vertex);
    while (!pending.empty()) {
        int vertex = pending.back();
        pending.pop_back();
        for (const Arc &arc : graph.arcs_from(vertex))
            if (paths.costs[arc.to] != UNBOUNDED) {
                paths.costs[arc.to] = UNBOUNDED;
                pending.push_back(arc.to);
            }
    }
}

} // namespace

Path ShortestPaths::path_to(const Graph &graph, int vertex) const {
    check_vertex(graph, vertex);
    Path path;
    if (!is_cost(costs[vertex]))
        return path;
    path.vertices.push_back(vertex);
    while (vertex != start) {
        path.edges.push_back(previous_edge[vertex]);
        vertex = graph.other_end(previous_edge[vertex], vertex);
        path.vertices.push_back(vertex);
    }
    std::reverse(path.vertices.begin(), path.vertices.end());
    std::reverse(path.edges.begin(), path.edges.end());
    return path;
}

ShortestPaths dijkstra(const Graph &graph, int start, const SearchObserver &observer) {
    for (const Edge &edge : graph.edges())
        if (edge.weight < 0)
            throw std::invalid_argument(
                "Dijkstra's algorithm needs weights of zero or more, and the edge from " +
                graph.name(edge.from) + " to " + graph.name(edge.to) + " has weight " +
                std::to_string(edge.weight));

    ShortestPaths paths = only_the_start(graph, start);
    std::vector<bool> taken(graph.vertex_count(), false);
    VertexHeap heap;
    heap.insert({0, start});

    HeapEntry nearest;
    while (heap.extract_min(nearest)) {
        // The heap has no operation to lower a cost, so a vertex goes in again with each lower cost that it
        // gets. The first time it comes out is with the lowest one, and the others are skipped.
        int vertex = nearest.vertex;
        if (taken[vertex])
            continue;
        taken[vertex] = true;
        if (observer)
            observer({SearchStep::Kind::take, vertex, -1, paths.costs});

        for (const Arc &arc : graph.arcs_from(vertex)) {
            Weight cost = paths.costs[vertex] + arc.weight;
            if (cost < paths.costs[arc.to]) {
                paths.costs[arc.to] = cost;
                paths.previous_edge[arc.to] = arc.edge;
                heap.insert({cost, arc.to});
                if (observer)
                    observer({SearchStep::Kind::relax, arc.to, arc.edge, paths.costs});
            }
        }
    }
    return paths;
}

ShortestPaths bellman_ford(const Graph &graph, int start, const SearchObserver &observer) {
    ShortestPaths paths = only_the_start(graph, start);

    // A vertex gets its cost from a negative cycle in two cases: when it still goes down after V - 1 rounds,
    // because a path without a cycle has at most V - 1 edges, and when it goes below minus the total weight,
    // because no path without a cycle is that cheap. The second one also keeps the costs from going down
    // without limit and overflowing.
    auto relax = [&](int from, int to, int edge, bool last_round) {
        Weight before = paths.costs[to];
        if (!is_cost(paths.costs[from]) || before == UNBOUNDED)
            return false;
        Weight cost = paths.costs[from] + graph.edges()[edge].weight;
        if (cost >= before)
            return false;
        paths.previous_edge[to] = edge;
        if (last_round || cost < -graph.total_weight()) {
            if (paths.negative_cycle.empty())
                paths.negative_cycle = cycle_behind(graph, paths.previous_edge, to);
            cost = UNBOUNDED;
        }
        paths.costs[to] = cost;
        if (observer)
            observer({SearchStep::Kind::relax, to, edge, paths.costs});
        return true;
    };

    bool changed = true;
    while (changed && paths.rounds < graph.vertex_count()) {
        changed = false;
        paths.rounds++;
        bool last_round = paths.rounds == graph.vertex_count();
        for (int number = 0; number < graph.edge_count(); number++) {
            const Edge &edge = graph.edges()[number];
            changed |= relax(edge.from, edge.to, number, last_round);
            if (!graph.directed())
                changed |= relax(edge.to, edge.from, number, last_round);
        }
        if (observer)
            observer({SearchStep::Kind::end_round, -1, -1, paths.costs});
    }
    spread_unbounded(graph, paths);
    return paths;
}

AllPairs::AllPairs(const Graph &graph)
    : vertices_(graph.vertex_count()), costs_(index(vertices_, 0), UNREACHABLE),
      first_edge_(costs_.size(), -1) {
    for (int vertex = 0; vertex < vertices_; vertex++)
        costs_[index(vertex, vertex)] = 0;
    // Of parallel edges the cheapest one stays, and a loop only when it is better than staying put.
    for (int vertex = 0; vertex < vertices_; vertex++)
        for (const Arc &arc : graph.arcs_from(vertex))
            if (arc.weight < costs_[index(vertex, arc.to)]) {
                costs_[index(vertex, arc.to)] = arc.weight;
                first_edge_[index(vertex, arc.to)] = arc.edge;
            }
}

void AllPairs::allow_intermediate(int middle) {
    // A walk from the middle vertex back to itself that costs less than zero can be repeated forever.
    bool unbounded = costs_[index(middle, middle)] < 0;
    const Weight *from_middle = &costs_[index(middle, 0)];
    for (int from = 0; from < vertices_; from++) {
        Weight to_middle = costs_[index(from, middle)];
        if (to_middle == UNREACHABLE)
            continue;
        Weight *row = &costs_[index(from, 0)];
        int *first_edges = &first_edge_[index(from, 0)];
        int first_edge = first_edges[middle];
        for (int to = 0; to < vertices_; to++) {
            if (from_middle[to] == UNREACHABLE || row[to] == UNBOUNDED)
                continue;
            if (unbounded || to_middle == UNBOUNDED || from_middle[to] == UNBOUNDED) {
                row[to] = UNBOUNDED;
            } else if (to_middle + from_middle[to] < row[to]) {
                row[to] = to_middle + from_middle[to];
                first_edges[to] = first_edge;
            }
        }
    }
}

Path AllPairs::path(const Graph &graph, int from, int to) const {
    check_vertex(graph, from);
    check_vertex(graph, to);
    Path path;
    if (!is_cost(cost(from, to)))
        return path;
    path.vertices.push_back(from);
    while (from != to) {
        int edge = first_edge_[index(from, to)];
        from = graph.other_end(edge, from);
        path.edges.push_back(edge);
        path.vertices.push_back(from);
    }
    return path;
}

bool AllPairs::has_negative_cycle() const {
    for (int vertex = 0; vertex < vertices_; vertex++)
        if (cost(vertex, vertex) == UNBOUNDED)
            return true;
    return false;
}

AllPairs floyd_warshall(const Graph &graph, const MatrixObserver &observer) {
    AllPairs pairs(graph);
    if (observer)
        observer(-1, pairs);
    for (int middle = 0; middle < graph.vertex_count(); middle++) {
        pairs.allow_intermediate(middle);
        if (observer)
            observer(middle, pairs);
    }
    return pairs;
}
