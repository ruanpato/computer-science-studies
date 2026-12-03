#include "maximum_flow.h"
#include "random_graph.h"
#include "tests.h"
#include <algorithm>
#include <limits>

namespace {

// Whether no edge carries more than it can, and what comes into each vertex goes out of it, but for the value
// that leaves the source and gets to the sink.
bool is_flow(const Graph &graph, const std::vector<Weight> &flow, int source, int sink, Weight value) {
    std::vector<Weight> balance(graph.vertex_count(), 0);
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        if (flow[number] > edge.weight || flow[number] < (graph.directed() ? 0 : -edge.weight))
            return false;
        balance[edge.from] -= flow[number];
        balance[edge.to] += flow[number];
    }
    balance[source] += value;
    balance[sink] -= value;
    return std::all_of(balance.begin(), balance.end(), [](Weight left) { return left == 0; });
}

// The capacity of the edges that go from one side to the other.
Weight capacity_between(const Graph &graph, const std::vector<bool> &source_side) {
    Weight sum = 0;
    for (const Edge &edge : graph.edges())
        if ((source_side[edge.from] && !source_side[edge.to]) ||
            (!graph.directed() && !source_side[edge.from] && source_side[edge.to]))
            sum += edge.weight;
    return sum;
}

// Whether the sides put the source and the sink apart, the cut has the edges between them and no other one,
// and the capacity is the value.
bool is_cut(const Graph &graph, const MaximumFlow &result, int source, int sink) {
    Weight sum = 0;
    for (int number : result.cut) {
        const Edge &edge = graph.edges()[number];
        if (result.source_side[edge.from] == result.source_side[edge.to])
            return false;
        sum += edge.weight;
    }
    return result.source_side[source] && !result.source_side[sink] && sum == result.value &&
           capacity_between(graph, result.source_side) == result.value;
}

bool is_right(const Graph &graph, const MaximumFlow &result, int source, int sink) {
    return is_flow(graph, result.flow, source, sink, result.value) && is_cut(graph, result, source, sink);
}

// The smallest capacity of all the ways to put the vertices on two sides.
Weight smallest_cut(const Graph &graph, int source, int sink) {
    Weight smallest = std::numeric_limits<Weight>::max();
    for (int set = 0; set < 1 << graph.vertex_count(); set++) {
        std::vector<bool> side;
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
            side.push_back((set >> vertex & 1) != 0);
        if (side[source] && !side[sink])
            smallest = std::min(smallest, capacity_between(graph, side));
    }
    return smallest;
}

// The largest value of all the flows, by trying every whole number in every edge from `number` on. It uses
// nothing of the theorem of the minimum cut.
Weight largest_flow(const Graph &graph, int source, int sink, std::vector<Weight> &flow,
                    std::size_t number = 0) {
    if (number == flow.size()) {
        Weight value = 0;
        for (int edge = 0; edge < graph.edge_count(); edge++) {
            value += graph.edges()[edge].from == source ? flow[edge] : 0;
            value -= graph.edges()[edge].to == source ? flow[edge] : 0;
        }
        return is_flow(graph, flow, source, sink, value) ? value : 0;
    }
    Weight capacity = graph.edges()[number].weight, largest = 0;
    for (flow[number] = graph.directed() ? 0 : -capacity; flow[number] <= capacity; flow[number]++)
        largest = std::max(largest, largest_flow(graph, source, sink, flow, number + 1));
    return largest;
}

void test_by_hand() {
    // Two units leave s, and each one has its own way to t.
    Graph square = graph_of("directed\nedge s a 1\nedge s b 1\nedge a t 1\nedge b t 1\n");
    CHECK(edmonds_karp(square, 0, square.find_vertex("t")).value == 2);

    // The shortest path, s-a-b-t, is in the way of the other two. The second path gets to b, takes the unit
    // of a-b back and sends it through c and d.
    Graph detour =
        graph_of("directed\nedge s a 1\nedge a b 1\nedge b t 1\nedge s e 1\nedge e b 1\nedge a c 1\n"
                 "edge c d 1\nedge d t 1\n");
    std::vector<std::vector<int>> paths;
    std::vector<bool> against;
    MaximumFlow result = edmonds_karp(detour, 0, detour.find_vertex("t"), [&](const Augmentation &step) {
        paths.push_back(step.path.edges);
        against = step.against;
        CHECK(step.amount == 1 && step.value == static_cast<Weight>(paths.size()));
        CHECK(is_flow(detour, step.flow, 0, 3, step.value));
    });
    CHECK(result.value == 2 && result.augmentations == 2);
    CHECK((paths == std::vector<std::vector<int>>{{0, 1, 2}, {3, 4, 1, 5, 6, 7}}));
    CHECK((against == std::vector<bool>{false, false, true, false, false, false}));
    CHECK((result.flow == std::vector<Weight>{1, 0, 1, 1, 1, 1, 1, 1}));
    CHECK(is_right(detour, result, 0, 3));

    // The same pipes with edges that go both ways carry the same, and one of them can carry backwards.
    Graph backwards = graph_of("undirected\nedge b a 5\nedge c b 3\n");
    MaximumFlow reversed = edmonds_karp(backwards, backwards.find_vertex("a"), backwards.find_vertex("c"));
    CHECK(reversed.value == 3 && (reversed.flow == std::vector<Weight>{-3, -3}));
    CHECK((reversed.cut == std::vector<int>{1}));
}

void test_edges_that_are_not_simple() {
    // Parallel edges are filled apart: 2 + 3.
    Graph parallel = graph_of("directed\nedge s t 2\nedge s t 3\n");
    CHECK((edmonds_karp(parallel, 0, 1).flow == std::vector<Weight>{2, 3}));
    CHECK((edmonds_karp(parallel, 0, 1).cut == std::vector<int>{0, 1}));

    // Two edges that go opposite ways are two edges: what one carries does not take room from the other.
    Graph opposite = graph_of("directed\nedge s t 2\nedge t s 7\n");
    CHECK(edmonds_karp(opposite, 0, 1).value == 2 && edmonds_karp(opposite, 1, 0).value == 7);
    CHECK((edmonds_karp(opposite, 0, 1).cut == std::vector<int>{0}));

    // An undirected edge has one capacity, whichever way it is used.
    Graph both_ways = graph_of("undirected\nedge s t 2\nedge t s 7\n");
    CHECK(edmonds_karp(both_ways, 0, 1).value == 9 && edmonds_karp(both_ways, 1, 0).value == 9);

    // Loops carry nothing, wherever they are, and an edge without capacity is in the cut and adds nothing.
    for (const char *kind : {"directed", "undirected"}) {
        Graph loops =
            graph_of(std::string(kind) + "\nedge s s 5\nedge s m 4\nedge m m 5\nedge m t 3\nedge t t 5\n"
                                         "edge s t 0\n");
        MaximumFlow result = edmonds_karp(loops, 0, 2);
        CHECK((result.flow == std::vector<Weight>{0, 3, 0, 3, 0, 0}));
        CHECK((result.cut == std::vector<int>{3, 5}) && is_right(loops, result, 0, 2));
    }

    // Nothing gets to t: the flow is 0, and the cut has no edge.
    Graph apart = graph_of("directed\nedge s a 5\nedge t a 5\n");
    MaximumFlow none = edmonds_karp(apart, 0, 2);
    CHECK(none.value == 0 && none.augmentations == 0 && none.cut.empty() && is_right(apart, none, 0, 2));
}

void test_limits() {
    Graph graph = graph_of("directed\nedge s t 1\nedge t s -1\n");
    CHECK(throws<std::invalid_argument>([&] { edmonds_karp(graph, 0, 1); }));
    Graph pair = graph_of("directed\nedge s t 1\n");
    CHECK(throws<std::invalid_argument>([&] { edmonds_karp(pair, 0, 0); }));
    CHECK(throws<std::invalid_argument>([&] { edmonds_karp(pair, 0, 2); }));
    CHECK(throws<std::invalid_argument>([&] { edmonds_karp(pair, -1, 1); }));

    // The graph refuses capacities whose sum could overflow, and those at the limit go through. The room of
    // an undirected edge that is full one way is twice its capacity the other way, which still fits.
    std::string largest = std::to_string(LARGEST_TOTAL_WEIGHT),
                half = std::to_string(LARGEST_TOTAL_WEIGHT / 2);
    CHECK(throws<GraphFileError>([&] { graph_of("directed\nedge s t " + largest + "\nedge s t 1\n"); }));
    for (const char *kind : {"directed", "undirected"}) {
        CHECK(edmonds_karp(graph_of(std::string(kind) + "\nedge s t " + largest), 0, 1).value ==
              LARGEST_TOTAL_WEIGHT);
        Graph halves = graph_of(std::string(kind) + "\nedge s t " + half + "\nedge s t " + half);
        CHECK(edmonds_karp(halves, 0, 1).value == LARGEST_TOTAL_WEIGHT / 2 * 2);
    }

    // With a depth-first search, a million of paths could go back and forth through a-b. The shortest paths
    // are two.
    Graph back_and_forth =
        graph_of("directed\nedge s a 1000000\nedge s b 1000000\nedge a b 1\nedge a t 1000000\n"
                 "edge b t 1000000\n");
    MaximumFlow result = edmonds_karp(back_and_forth, 0, back_and_forth.find_vertex("t"));
    CHECK(result.value == 2000000 && result.augmentations == 2);
}

// The flow of a random graph between its first two vertices is one, is as large as the cut, and is as large
// as what `largest` finds.
template <typename Largest>
void check_random(std::uint64_t seed, int graphs, int vertices, int edges, Weight capacity, Largest largest) {
    std::mt19937_64 random(seed);
    int right = 0;
    for (int number = 0; number < graphs; number++) {
        Graph graph = random_graph(random, number % 2 == 0, 2 + static_cast<int>(random() % (vertices - 1)),
                                   static_cast<int>(random() % (edges + 1)), {0, capacity});
        std::size_t shortest = 0;
        bool in_order = true;
        MaximumFlow result = edmonds_karp(graph, 0, 1, [&](const Augmentation &step) {
            in_order = in_order && step.path.edges.size() >= shortest; // the paths never get shorter
            shortest = step.path.edges.size();
        });
        right += in_order && is_right(graph, result, 0, 1) && result.value == largest(graph, result);
    }
    CHECK(right == graphs);
}

} // namespace

void test_maximum_flow() {
    test_by_hand();
    test_edges_that_are_not_simple();
    test_limits();
    check_random(125, 2000, 7, 14, 9,
                 [](const Graph &graph, const MaximumFlow &) { return smallest_cut(graph, 0, 1); });
    check_random(126, 1000, 5, 6, 2, [](const Graph &graph, const MaximumFlow &) {
        std::vector<Weight> flow(graph.edge_count());
        return largest_flow(graph, 0, 1, flow);
    });
    // Too large to try everything. A flow as large as a cut is the largest one, and is_right() compares the
    // two.
    check_random(127, 200, 60, 500, 1000,
                 [](const Graph &, const MaximumFlow &result) { return result.value; });
}
