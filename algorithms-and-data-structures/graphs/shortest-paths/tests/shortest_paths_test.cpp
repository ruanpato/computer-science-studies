#include "../src/graph_file.h"
#include "../src/random_graph.h"
#include "../src/shortest_paths.h"
#include "check.h"
#include <algorithm>
#include <sstream>

namespace {

Graph graph_of(const std::string &text) {
    std::istringstream input(text);
    return read_graph(input, "test");
}

// Whether each edge of a path leaves its vertex and enters the next one.
bool follows_edges(const Graph &graph, const Path &path) {
    if (path.vertices.size() != path.edges.size() + 1)
        return false;
    for (std::size_t i = 0; i < path.edges.size(); i++) {
        const Edge &edge = graph.edges()[path.edges[i]];
        bool forward = edge.from == path.vertices[i] && edge.to == path.vertices[i + 1];
        bool backward = edge.to == path.vertices[i] && edge.from == path.vertices[i + 1];
        if (!forward && !(backward && !graph.directed()))
            return false;
    }
    return true;
}

// Whether a path goes from one vertex to another, at most once through each, and costs what it should. A
// vertex without a cost has no path.
bool is_path_of(const Graph &graph, const Path &path, int from, int to, Weight cost) {
    if (!is_cost(cost))
        return path.empty();
    std::vector<int> once = path.vertices;
    std::sort(once.begin(), once.end());
    return follows_edges(graph, path) && path.vertices.front() == from && path.vertices.back() == to &&
           path.cost(graph) == cost && std::adjacent_find(once.begin(), once.end()) == once.end();
}

bool is_negative_cycle(const Graph &graph, const Path &cycle) {
    return !cycle.edges.empty() && follows_edges(graph, cycle) &&
           cycle.vertices.front() == cycle.vertices.back() && cycle.cost(graph) < 0;
}

// What the costs have to be, by trying every path and every cycle that goes at most once through each vertex.
// It shares nothing with the algorithms, and its time grows with the factorial of the number of vertices.
class TryEverything {
  public:
    explicit TryEverything(const Graph &graph)
        : graph_(graph), vertices_(graph.vertex_count()), costs_(vertices_ * vertices_, UNREACHABLE),
          on_negative_cycle_(vertices_, false), visited_(vertices_, false) {
        for (int start = 0; start < vertices_; start++)
            walk(start, start, 0);
    }

    Weight cost(int from, int to) const {
        for (int middle = 0; middle < vertices_; middle++)
            if (on_negative_cycle_[middle] && reaches(from, middle) && reaches(middle, to))
                return UNBOUNDED;
        return costs_[from * vertices_ + to];
    }

  private:
    bool reaches(int from, int to) const {
        return costs_[from * vertices_ + to] != UNREACHABLE;
    }

    void walk(int start, int vertex, Weight cost) {
        Weight &cheapest = costs_[start * vertices_ + vertex];
        cheapest = std::min(cheapest, cost);
        visited_[vertex] = true;
        for (const Arc &arc : graph_.arcs_from(vertex)) {
            if (arc.to == start && cost + arc.weight < 0)
                on_negative_cycle_[start] = true;
            if (!visited_[arc.to])
                walk(start, arc.to, cost + arc.weight);
        }
        visited_[vertex] = false;
    }

    const Graph &graph_;
    int vertices_;
    std::vector<Weight> costs_;
    std::vector<bool> on_negative_cycle_, visited_;
};

// Whether a search gives the costs of the matrix, with paths that cost that much, and a negative cycle that
// the start reaches exactly when there is a vertex without a lowest cost.
bool search_agrees(const Graph &graph, const ShortestPaths &found, const AllPairs &pairs) {
    bool unbounded = false;
    for (int to = 0; to < graph.vertex_count(); to++) {
        Weight cost = pairs.cost(found.start, to);
        unbounded = unbounded || cost == UNBOUNDED;
        if (found.costs[to] != cost || !is_path_of(graph, found.path_to(graph, to), found.start, to, cost))
            return false;
    }
    if (!unbounded)
        return found.negative_cycle.empty();
    return is_negative_cycle(graph, found.negative_cycle) &&
           pairs.cost(found.start, found.negative_cycle.vertices[0]) == UNBOUNDED;
}

bool matrix_has_its_paths(const Graph &graph, const AllPairs &pairs) {
    for (int from = 0; from < graph.vertex_count(); from++)
        for (int to = 0; to < graph.vertex_count(); to++)
            if (!is_path_of(graph, pairs.path(graph, from, to), from, to, pairs.cost(from, to)))
                return false;
    return true;
}

bool matrix_is_right(const Graph &graph, const AllPairs &pairs) {
    TryEverything right(graph);
    for (int from = 0; from < graph.vertex_count(); from++)
        for (int to = 0; to < graph.vertex_count(); to++)
            if (pairs.cost(from, to) != right.cost(from, to))
                return false;
    return true;
}

// The three algorithms agree on every pair of vertices.
void check_all(const Graph &graph, bool negative_weights) {
    AllPairs pairs = floyd_warshall(graph);
    CHECK(matrix_has_its_paths(graph, pairs));
    bool agree = true;
    for (int start = 0; start < graph.vertex_count(); start++) {
        agree = agree && search_agrees(graph, bellman_ford(graph, start), pairs);
        if (!negative_weights)
            agree = agree && search_agrees(graph, dijkstra(graph, start), pairs);
    }
    CHECK(agree);
}

void test_by_hand() {
    // From a, the edge to b costs 4 and the way around through c costs 2 + 1 = 3. From b, d costs 5 more: 8
    // in all, less than the 10 of c-d. Nothing goes to e.
    Graph graph =
        graph_of("undirected\nedge a b 4\nedge a c 2\nedge c b 1\nedge b d 5\nedge c d 8\nvertex e\n");
    std::vector<Weight> from_a{0, 3, 2, 8, UNREACHABLE};
    ShortestPaths by_dijkstra = dijkstra(graph, 0);
    CHECK(by_dijkstra.costs == from_a);
    CHECK((by_dijkstra.path_to(graph, 3).vertices == std::vector<int>{0, 2, 1, 3}));
    CHECK((by_dijkstra.path_to(graph, 3).edges == std::vector<int>{1, 2, 3}));
    CHECK((by_dijkstra.path_to(graph, 0).vertices == std::vector<int>{0}));
    CHECK(by_dijkstra.path_to(graph, 4).empty());
    CHECK(bellman_ford(graph, 0).costs == from_a);
    CHECK(floyd_warshall(graph).cost(3, 0) == 8 && floyd_warshall(graph).cost(3, 2) == 6);
    check_all(graph, false);

    // From s, b costs 5 and a costs 5 - 4 = 1 through it, less than the edge of cost 2; c costs 1 + 3 = 4.
    // Dijkstra's algorithm would be done with a before it gets to b.
    graph = graph_of("directed\nedge s a 2\nedge s b 5\nedge b a -4\nedge a c 3\n");
    CHECK((bellman_ford(graph, 0).costs == std::vector<Weight>{0, 1, 5, 4}));
    CHECK(throws<std::invalid_argument>([&] { dijkstra(graph, 0); }));
    CHECK(throws<std::invalid_argument>(
        [&] { dijkstra(graph, 3); })); // also when the start does not reach the edge
    check_all(graph, true);
}

void test_edge_cases() {
    // One vertex, without edges and with each kind of loop.
    for (const char *loop : {"", "edge a a 3\n", "edge a a 0\n"}) {
        Graph graph = graph_of(std::string("directed\n") + (*loop == '\0' ? "vertex a\n" : loop));
        CHECK(dijkstra(graph, 0).costs[0] == 0 && bellman_ford(graph, 0).costs[0] == 0);
        check_all(graph, false);
    }
    Graph graph = graph_of("directed\nedge a a -1\n");
    CHECK(bellman_ford(graph, 0).costs[0] == UNBOUNDED);
    CHECK((bellman_ford(graph, 0).negative_cycle.vertices == std::vector<int>{0, 0}));
    check_all(graph, true);

    // Of parallel edges the cheapest one is in the path, whatever their order.
    graph = graph_of("directed\nedge a b 9\nedge a b 4\nedge a b 6\n");
    CHECK((dijkstra(graph, 0).path_to(graph, 1).edges == std::vector<int>{1}));
    CHECK((bellman_ford(graph, 0).path_to(graph, 1).edges == std::vector<int>{1}));
    CHECK((floyd_warshall(graph).path(graph, 0, 1).edges == std::vector<int>{1}));

    // a-b-c-a costs -1 each time around, and it goes on to d. No edge joins e and f to the
    // cycle, so from e the cost of d is right.
    graph = graph_of("directed\nedge a b 1\nedge b c 2\nedge c a -4\nedge c d 5\nedge e f 3\nedge f d 1\n");
    ShortestPaths from_a = bellman_ford(graph, 0), from_e = bellman_ford(graph, graph.find_vertex("e"));
    CHECK((from_a.costs ==
           std::vector<Weight>{UNBOUNDED, UNBOUNDED, UNBOUNDED, UNBOUNDED, UNREACHABLE, UNREACHABLE}));
    CHECK(from_a.negative_cycle.edges.size() == 3 && from_a.negative_cycle.cost(graph) == -1);
    CHECK((from_e.costs == std::vector<Weight>{UNREACHABLE, UNREACHABLE, UNREACHABLE, 4, 0, 3}));
    CHECK(from_e.negative_cycle.empty());
    CHECK(floyd_warshall(graph).has_negative_cycle());
    check_all(graph, true);

    // A cycle that costs exactly 0 is not a negative one.
    graph = graph_of("directed\nedge a b 1\nedge b c 2\nedge c a -3\nedge c d 5\n");
    CHECK((bellman_ford(graph, 0).costs == std::vector<Weight>{0, 1, 3, 8}));
    CHECK(!floyd_warshall(graph).has_negative_cycle());
    check_all(graph, true);

    // An undirected edge with a negative weight is a negative cycle: go and come back.
    graph = graph_of("undirected\nedge a b -1\nedge b c 9\nedge d e 2\n");
    CHECK((bellman_ford(graph, 0).costs ==
           std::vector<Weight>{UNBOUNDED, UNBOUNDED, UNBOUNDED, UNREACHABLE, UNREACHABLE}));
    CHECK((bellman_ford(graph, 3).costs == std::vector<Weight>{UNREACHABLE, UNREACHABLE, UNREACHABLE, 0, 2}));
    check_all(graph, true);

    CHECK(throws<std::out_of_range>([&] { bellman_ford(graph, 5); }));
    CHECK(throws<std::out_of_range>([&] { dijkstra(graph_of("directed"), 0); }));
    CHECK(throws<std::out_of_range>([&] { floyd_warshall(graph).path(graph, 0, -1); }));
}

// The sanitizers stop the tests at the first sum that overflows.
void test_the_largest_weights() {
    constexpr Weight HALF = LARGEST_TOTAL_WEIGHT / 2;
    for (Weight sign : {1, -1}) {
        Graph path(true);
        for (const char *name : {"a", "b", "c", "d"})
            path.add_vertex(name);
        path.add_edge(0, 1, sign * HALF);
        path.add_edge(1, 2, sign * HALF);
        path.add_edge(2, 3, sign);
        CHECK(bellman_ford(path, 0).costs[3] == sign * LARGEST_TOTAL_WEIGHT);
        CHECK(sign < 0 || dijkstra(path, 0).costs[3] == LARGEST_TOTAL_WEIGHT);
        check_all(path, sign < 0);
    }

    // A negative cycle with such weights, and 100 vertices: the costs would overflow long before the last
    // round.
    Graph cycle(true);
    for (int vertex = 0; vertex < 100; vertex++)
        cycle.add_vertex(std::to_string(vertex));
    cycle.add_edge(0, 1, -HALF);
    cycle.add_edge(1, 0, -HALF);
    cycle.add_edge(1, 2, 1);
    ShortestPaths found = bellman_ford(cycle, 0);
    CHECK(found.costs[0] == UNBOUNDED && found.costs[2] == UNBOUNDED && found.costs[3] == UNREACHABLE);
    CHECK(is_negative_cycle(cycle, found.negative_cycle));
    check_all(cycle, true);

    // With negative cycles everywhere, the numbers of a matrix that does not stop them grow exponentially
    // with the number of vertices, and these would not fit in 64 bits.
    Graph all_negative(true);
    for (int vertex = 0; vertex < 80; vertex++)
        all_negative.add_vertex(std::to_string(vertex));
    for (int from = 0; from < 80; from++)
        for (int to = 0; to < 80; to++)
            if (from != to)
                all_negative.add_edge(from, to, -1);
    AllPairs pairs = floyd_warshall(all_negative);
    CHECK(pairs.cost(0, 0) == UNBOUNDED && pairs.cost(3, 70) == UNBOUNDED && pairs.cost(79, 1) == UNBOUNDED);
}

void test_random_graphs() {
    std::mt19937_64 random(79);
    // Small enough to try every path. Few different weights give many ties and cycles of cost 0.
    for (int round = 0; round < 1500; round++) {
        int vertices = 1 + static_cast<int>(random() % 6), edges = static_cast<int>(random() % 15);
        WeightRange weights = round % 3 == 0   ? WeightRange{0, 2}
                              : round % 3 == 1 ? WeightRange{-2, 6}
                                               : WeightRange{-1, 3};
        Graph graph = random_graph(random, round % 4 != 0, vertices, edges, weights);
        CHECK(matrix_is_right(graph, floyd_warshall(graph)));
        check_all(graph, weights.smallest < 0);
    }
    // Larger ones: the three algorithms agree.
    for (int round = 0; round < 60; round++) {
        int vertices = 20 + static_cast<int>(random() % 30);
        bool directed = round % 2 == 0;
        check_all(random_graph(random, directed, vertices, 2 * vertices, {0, 100}), false);
        check_all(random_graph(random, directed, vertices, 2 * vertices, {0, 1}), false);
        check_all(random_graph(random, true, vertices, 2 * vertices, {-3, 100}), true);
        check_all(random_dense_graph(random, vertices, {1, 1000}), false);
    }
}

void test_observers() {
    Graph graph = graph_of("directed\nedge a b 4\nedge a c 1\nedge c b 2\nvertex d\n");
    std::vector<int> taken;
    int lowered = 0;
    dijkstra(graph, 0, [&](const SearchStep &step) {
        if (step.kind == SearchStep::Kind::take)
            taken.push_back(step.vertex);
        else if (graph.edges()[step.edge].to == step.vertex)
            lowered++;
    });
    CHECK((taken == std::vector<int>{0, 2, 1}) &&
          lowered == 3); // b goes into the heap twice and comes out once

    int rounds = 0, middles = 0;
    ShortestPaths result = bellman_ford(
        graph, 0, [&](const SearchStep &step) { rounds += step.kind == SearchStep::Kind::end_round; });
    CHECK(rounds == 2 && result.rounds == 2); // the second one changes nothing, and it stops
    floyd_warshall(graph, [&](int middle, const AllPairs &) { middles += middle == middles - 1; });
    CHECK(middles == 5);
}

} // namespace

void test_shortest_paths() {
    test_by_hand();
    test_edge_cases();
    test_the_largest_weights();
    test_random_graphs();
    test_observers();
}
