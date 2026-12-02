#include "../src/graph_file.h"
#include "../src/random_graph.h"
#include "../src/shortest_paths.h"
#include "../src/topological_sort.h"
#include "check.h"
#include <algorithm>
#include <numeric>
#include <sstream>

namespace {

Graph graph_of(const std::string &text) {
    std::istringstream input(text);
    return read_graph(input, "test");
}

// Whether the order has every vertex once, and every edge goes forward in it.
bool is_order_of(const Graph &graph, const std::vector<int> &order) {
    std::vector<int> position(graph.vertex_count(), -1);
    for (std::size_t i = 0; i < order.size(); i++)
        position[order[i]] = static_cast<int>(i);
    if (static_cast<int>(order.size()) != graph.vertex_count() ||
        std::count(position.begin(), position.end(), -1) > 0)
        return false;
    return std::all_of(graph.edges().begin(), graph.edges().end(),
                       [&](const Edge &edge) { return position[edge.from] < position[edge.to]; });
}

bool is_cycle_of(const Graph &graph, const Path &cycle) {
    if (cycle.edges.empty() || cycle.vertices.size() != cycle.edges.size() + 1 ||
        cycle.vertices.front() != cycle.vertices.back())
        return false;
    for (std::size_t i = 0; i < cycle.edges.size(); i++) {
        const Edge &edge = graph.edges()[cycle.edges[i]];
        if (edge.from != cycle.vertices[i] || edge.to != cycle.vertices[i + 1])
            return false;
    }
    return true;
}

// Both algorithms give an order, or both give a cycle.
void check_both(const Graph &graph, bool has_cycle) {
    for (const TopologicalOrder &result : {sort_by_kahn(graph), sort_by_depth_first_search(graph)}) {
        CHECK(has_cycle ? result.order.empty() : is_order_of(graph, result.order));
        CHECK(has_cycle ? is_cycle_of(graph, result.cycle) : result.cycle.empty());
    }
}

// A graph has a cycle when an edge goes to a vertex that reaches the start of the edge.
bool has_cycle(const Graph &graph) {
    AllPairs pairs = floyd_warshall(graph);
    return std::any_of(graph.edges().begin(), graph.edges().end(),
                       [&](const Edge &edge) { return pairs.cost(edge.to, edge.from) != UNREACHABLE; });
}

} // namespace

void test_topological_sort() {
    // a goes first in any order, d last, and b and c can go either way.
    Graph diamond = graph_of("directed\nedge a b\nedge a c\nedge b d\nedge c d\n");
    CHECK((sort_by_kahn(diamond).order == std::vector<int>{0, 1, 2, 3}));
    CHECK((sort_by_depth_first_search(diamond).order == std::vector<int>{0, 2, 1, 3}));
    check_both(diamond, false);

    check_both(graph_of("directed"), false);
    check_both(graph_of("directed\nvertex a\nvertex b\n"), false);
    check_both(graph_of("directed\nedge a b\nedge a b\nedge b c\n"), false); // parallel edges
    check_both(graph_of("directed\nedge a b\nedge b b\n"), true);            // a loop is a cycle
    check_both(graph_of("directed\nedge a b\nedge b a\n"), true);

    // The cycle is b-c-d, with a vertex before it and another after it, which are not in what is returned.
    Graph lasso = graph_of("directed\nedge a b\nedge b c\nedge c d\nedge d b\nedge d e\n");
    check_both(lasso, true);
    CHECK(sort_by_kahn(lasso).cycle.edges.size() == 3 &&
          sort_by_depth_first_search(lasso).cycle.edges.size() == 3);

    CHECK(throws<std::invalid_argument>([] { sort_by_kahn(graph_of("undirected\nedge a b\n")); }));
    CHECK(throws<std::invalid_argument>(
        [] { sort_by_depth_first_search(graph_of("undirected\nedge a b\n")); }));

    // A path so long that a recursive search would overflow the stack of the program.
    Graph path(true);
    for (int vertex = 0; vertex < 300000; vertex++) {
        path.add_vertex(std::to_string(vertex));
        if (vertex > 0)
            path.add_edge(vertex - 1, vertex);
    }
    check_both(path, false);

    std::mt19937_64 random(79);
    int with_cycle = 0;
    for (int round = 0; round < 400; round++) {
        int vertices = 1 + static_cast<int>(random() % 12);
        Graph graph =
            random_graph(random, true, vertices, static_cast<int>(random() % (2 * vertices)), {1, 1});
        with_cycle += has_cycle(graph);
        check_both(graph, has_cycle(graph));

        // The same edges, turned to go forward in a random order of the vertices: no cycle is left.
        std::vector<int> position(vertices);
        std::iota(position.begin(), position.end(), 0);
        std::shuffle(position.begin(), position.end(), random);
        Graph acyclic(true);
        for (int vertex = 0; vertex < vertices; vertex++)
            acyclic.add_vertex(graph.name(vertex));
        for (const Edge &edge : graph.edges())
            if (edge.from != edge.to)
                acyclic.add_edge(position[edge.from] < position[edge.to] ? edge.from : edge.to,
                                 position[edge.from] < position[edge.to] ? edge.to : edge.from);
        check_both(acyclic, false);
    }
    CHECK(with_cycle > 50 && with_cycle < 350); // the random graphs are of both kinds

    std::vector<std::vector<int>> queues;
    sort_by_kahn(diamond, [&](const SortStep &step) { queues.push_back(step.waiting); });
    CHECK((queues == std::vector<std::vector<int>>{{1, 2}, {2}, {3}, {}}));
    int entered = 0, left = 0;
    sort_by_depth_first_search(diamond, [&](const SortStep &step) {
        entered += step.kind == SortStep::Kind::enter;
        left += step.kind == SortStep::Kind::leave;
    });
    CHECK(entered == 4 && left == 4);
}
