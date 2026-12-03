#include "colouring.h"
#include "matching.h"
#include "random_graph.h"
#include "tests.h"
#include <algorithm>

namespace {

bool share_no_vertex(const Graph &graph, const std::vector<int> &edges) {
    std::vector<bool> used(graph.vertex_count(), false);
    for (int number : edges) {
        const Edge &edge = graph.edges()[number];
        if (used[edge.from] || used[edge.to])
            return false;
        used[edge.from] = used[edge.to] = true;
    }
    return true;
}

bool covers(const Graph &graph, const std::vector<int> &vertices) {
    auto has = [&](int vertex) {
        return std::find(vertices.begin(), vertices.end(), vertex) != vertices.end();
    };
    return std::all_of(graph.edges().begin(), graph.edges().end(),
                       [&](const Edge &edge) { return has(edge.from) || has(edge.to); });
}

// The size of the largest set of edges that share no vertex, by taking and by leaving each one.
int try_everything(const Graph &graph, std::vector<bool> &used, int number) {
    if (number == graph.edge_count())
        return 0;
    int largest = try_everything(graph, used, number + 1);
    const Edge &edge = graph.edges()[number];
    if (!used[edge.from] && !used[edge.to]) {
        used[edge.from] = used[edge.to] = true;
        largest = std::max(largest, 1 + try_everything(graph, used, number + 1));
        used[edge.from] = used[edge.to] = false;
    }
    return largest;
}

bool is_odd_cycle(const Graph &graph, const Path &cycle) {
    if (cycle.edges.size() % 2 == 0 || cycle.vertices.size() != cycle.edges.size() + 1 ||
        cycle.vertices.front() != cycle.vertices.back())
        return false;
    for (std::size_t i = 0; i < cycle.edges.size(); i++) {
        const Edge &edge = graph.edges()[cycle.edges[i]];
        int from = cycle.vertices[i], to = cycle.vertices[i + 1];
        if (!(edge.from == from && edge.to == to) && !(edge.from == to && edge.to == from))
            return false;
    }
    std::vector<int> once(cycle.vertices.begin() + 1, cycle.vertices.end());
    std::sort(once.begin(), once.end());
    return std::adjacent_find(once.begin(), once.end()) == once.end();
}

void test_by_hand() {
    // a can only go with x, so b has to leave x to it.
    Graph graph = graph_of("undirected\nedge b x\nedge b y\nedge a x\nvertex z\n");
    Matching matching = largest_matching(graph, two_sides(graph).left);
    CHECK((matching.edges == std::vector<int>{1, 2}));
    CHECK(matching.cover.size() == 2 && covers(graph, matching.cover));

    CHECK(largest_matching(graph_of("undirected\n"), {}).edges.empty());
    Graph parallel =
        graph_of("directed\nedge a x -3\nedge x a 8\n"); // neither the direction nor the weight counts
    CHECK(largest_matching(parallel, two_sides(parallel).left).edges.size() == 1);

    CHECK((two_sides(graph_of("undirected\nvertex a\nedge a a\n")).odd_cycle.edges == std::vector<int>{0}));
    Graph triangle = graph_of("undirected\nedge a b\nedge b c\nedge c a\n");
    CHECK(is_odd_cycle(triangle, two_sides(triangle).odd_cycle));
    CHECK(throws<std::invalid_argument>([&] { largest_matching(triangle, {true, false, true}); }));
    CHECK(throws<std::invalid_argument>([&] { largest_matching(triangle, {true, false}); }));
}

void test_random() {
    std::mt19937_64 random(125);
    int right = 0, bipartite = 0;
    constexpr int GRAPHS = 2000;
    for (int number = 0; number < GRAPHS; number++) {
        int vertices = 1 + static_cast<int>(random() % 9);
        Graph graph =
            random_graph(random, number % 2 == 0, vertices, static_cast<int>(random() % 12), {1, 1});
        // Half of the graphs lose the edges inside a side that is drawn first, and so have two sides.
        if (number % 4 < 2) {
            Graph halves(graph.directed());
            for (int vertex = 0; vertex < vertices; vertex++)
                halves.add_vertex(graph.name(vertex));
            for (const Edge &edge : graph.edges())
                if (edge.from % 2 != edge.to % 2)
                    halves.add_edge(edge.from, edge.to);
            graph = halves;
        }
        TwoSides sides = two_sides(graph);
        if (sides.odd_cycle.empty()) {
            bipartite++;
            Matching matching = largest_matching(graph, sides.left);
            std::vector<bool> used(vertices, false);
            bool largest = static_cast<int>(matching.edges.size()) == try_everything(graph, used, 0);
            right += largest && share_no_vertex(graph, matching.edges) && covers(graph, matching.cover) &&
                     matching.cover.size() == matching.edges.size() && dsatur(graph).colours <= 2;
        } else {
            bool loop = std::any_of(graph.edges().begin(), graph.edges().end(),
                                    [](const Edge &edge) { return edge.from == edge.to; });
            right += is_odd_cycle(graph, sides.odd_cycle) && (loop || fewest_colours(graph).colours > 2);
        }
    }
    CHECK(right == GRAPHS);
    CHECK(bipartite > GRAPHS / 2 && bipartite < GRAPHS);
}

} // namespace

void test_matching() {
    test_by_hand();
    test_random();
}
