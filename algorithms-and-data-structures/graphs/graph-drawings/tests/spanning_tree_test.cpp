#include "random_graph.h"
#include "spanning_tree.h"
#include "tests.h"
#include <algorithm>
#include <numeric>

namespace {

// How many trees a set of edges leaves, or -1 when it has a cycle.
int trees_of(const Graph &graph, const std::vector<int> &edges) {
    std::vector<int> group(graph.vertex_count());
    std::iota(group.begin(), group.end(), 0);
    int trees = graph.vertex_count();
    for (int number : edges) {
        int from = group[graph.edges()[number].from], to = group[graph.edges()[number].to];
        if (from == to)
            return -1;
        std::replace(group.begin(), group.end(), from, to);
        trees--;
    }
    return trees;
}

// The fewest trees and the lowest cost with that many, from all the sets of edges.
std::pair<int, Weight> best_of_all(const Graph &graph) {
    std::pair<int, Weight> best{graph.vertex_count(), 0};
    for (unsigned set = 0; set < 1U << graph.edge_count(); set++) {
        std::vector<int> edges;
        Weight cost = 0;
        for (int number = 0; number < graph.edge_count(); number++)
            if ((set >> number & 1) != 0) {
                edges.push_back(number);
                cost += graph.edges()[number].weight;
            }
        int trees = trees_of(graph, edges);
        if (trees > 0)
            best = std::min(best, {trees, cost});
    }
    return best;
}

// Edges of the same weight are taken in the order of minimum-spanning-tree.
void test_ties() {
    Graph graph = graph_of("undirected\nvertex a\nvertex b\nvertex c\nvertex d\n"
                           "edge d c\nedge b d\nedge a b\nedge a c\n");
    CHECK((kruskal(graph).edges == std::vector<int>{2, 3, 1}));
    // From a: b has the lowest number, then c, and then d is brought in from c, which has a higher number
    // than b.
    CHECK((prim(graph, 0).edges == std::vector<int>{2, 3, 0}));
}

void test_directed() {
    Graph graph = graph_of("directed\nedge a b\n");
    CHECK(throws<std::invalid_argument>([&] { prim(graph, 0); }));
    CHECK(throws<std::invalid_argument>([&] { kruskal(graph); }));
}

// With loops, parallel edges, negative weights and graphs in several pieces, no set of edges is better.
void test_against_all_sets() {
    std::mt19937_64 random(1956);
    for (int round = 0; round < 300; round++) {
        int vertices = 1 + static_cast<int>(random() % 6);
        Graph graph = random_graph(random, false, vertices, static_cast<int>(random() % 10), {-3, 6});
        std::vector<int> in_order;
        SpanningTree tree = kruskal(graph, [&](const TreeEvent &event) {
            if (event.chosen)
                in_order.push_back(event.edge);
        });
        auto [trees, cost] = best_of_all(graph);
        CHECK(in_order == tree.edges);
        CHECK(trees_of(graph, tree.edges) == trees);
        CHECK(tree.cost == cost);

        // Prim's algorithm from a vertex of each piece: the trees together cost the same.
        std::vector<bool> covered(vertices, false);
        std::vector<int> edges;
        Weight sum = 0;
        for (int start = 0; start < vertices; start++) {
            if (covered[start])
                continue;
            covered[start] = true;
            SpanningTree piece =
                prim(graph, start, [&](const TreeEvent &event) { covered[event.vertex] = true; });
            edges.insert(edges.end(), piece.edges.begin(), piece.edges.end());
            sum += piece.cost;
        }
        CHECK(trees_of(graph, edges) == trees);
        CHECK(sum == cost);
    }
}

} // namespace

void test_spanning_tree() {
    test_ties();
    test_directed();
    test_against_all_sets();
}
