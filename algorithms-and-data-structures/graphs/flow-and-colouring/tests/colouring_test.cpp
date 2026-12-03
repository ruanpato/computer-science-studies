#include "colouring.h"
#include "random_graph.h"
#include "tests.h"
#include <algorithm>

namespace {

// Whether every vertex has a colour, no edge joins two of the same, and the number of colours is right.
bool is_colouring(const Graph &graph, const Colouring &result) {
    if (static_cast<int>(result.colour.size()) != graph.vertex_count())
        return false;
    for (const Edge &edge : graph.edges())
        if (result.colour[edge.from] == result.colour[edge.to])
            return false;
    for (int colour = 0; colour < result.colours; colour++)
        if (std::find(result.colour.begin(), result.colour.end(), colour) == result.colour.end())
            return false;
    return std::all_of(result.colour.begin(), result.colour.end(),
                       [&](int colour) { return colour >= 0 && colour < result.colours; });
}

// The fewest colours, worked out for every set of vertices from the smaller ones: a set needs one colour more
// than what is left of it without a subset where no two are neighbours. It colours no vertex, unlike the
// search that it checks.
int chromatic_number(const Graph &graph) {
    int vertices = graph.vertex_count();
    std::vector<int> neighbours(vertices, 0);
    for (const Edge &edge : graph.edges()) {
        neighbours[edge.from] |= 1 << edge.to;
        neighbours[edge.to] |= 1 << edge.from;
    }
    std::vector<bool> independent(1 << vertices, true);
    std::vector<int> fewest(1 << vertices, 0);
    for (int set = 1; set < 1 << vertices; set++) {
        for (int vertex = 0; vertex < vertices; vertex++)
            if ((set >> vertex & 1) != 0 && (neighbours[vertex] & set) != 0)
                independent[set] = false;
        fewest[set] = vertices;
        for (int subset = set; subset != 0; subset = (subset - 1) & set)
            if (independent[subset])
                fewest[set] = std::min(fewest[set], fewest[set ^ subset] + 1);
    }
    return fewest.back();
}

int largest_degree(const Graph &graph) {
    std::vector<int> degrees(graph.vertex_count(), 0);
    for (const Edge &edge : graph.edges()) {
        degrees[edge.from]++;
        degrees[edge.to]++;
    }
    return degrees.empty() ? 0 : *std::max_element(degrees.begin(), degrees.end());
}

Graph cycle(int vertices) {
    Graph graph(false);
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_vertex(std::to_string(vertex));
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_edge(vertex, (vertex + 1) % vertices);
    return graph;
}

Graph complete(int vertices) {
    Graph graph(false);
    for (int vertex = 0; vertex < vertices; vertex++) {
        graph.add_vertex(std::to_string(vertex));
        for (int other = 0; other < vertex; other++)
            graph.add_edge(other, vertex);
    }
    return graph;
}

// The graph of Petersen: a ring of five, a star of five, and a spoke from each vertex of the ring to one of
// the star.
Graph petersen() {
    Graph graph = cycle(5);
    for (int vertex = 5; vertex < 10; vertex++)
        graph.add_vertex(std::to_string(vertex));
    for (int vertex = 0; vertex < 5; vertex++) {
        graph.add_edge(vertex, vertex + 5);
        graph.add_edge(vertex + 5, (vertex + 2) % 5 + 5);
    }
    return graph;
}

// The construction of Mycielski: a copy of each vertex, with the neighbours of the original, and a vertex
// joined to all the copies. It needs one colour more than the graph, and has no triangle if the graph has
// none.
Graph mycielski(const Graph &graph) {
    int vertices = graph.vertex_count();
    Graph larger(false);
    for (int vertex = 0; vertex < 2 * vertices + 1; vertex++)
        larger.add_vertex(std::to_string(vertex));
    for (const Edge &edge : graph.edges()) {
        larger.add_edge(edge.from, edge.to);
        larger.add_edge(edge.from, edge.to + vertices);
        larger.add_edge(edge.from + vertices, edge.to);
    }
    for (int vertex = 0; vertex < vertices; vertex++)
        larger.add_edge(vertex + vertices, 2 * vertices);
    return larger;
}

void test_known() {
    struct Known {
        Graph graph;
        int fewest;
    };
    // A ring of five needs 3 colours, its construction 4 and the next one 5, and none of them has a triangle.
    for (const Known &known : {Known{Graph(false), 0},
                               {complete(1), 1},
                               {complete(6), 6},
                               {cycle(6), 2},
                               {cycle(7), 3},
                               {petersen(), 3},
                               {mycielski(cycle(5)), 4},
                               {mycielski(mycielski(cycle(5))), 5}}) {
        CHECK(fewest_colours(known.graph).colours == known.fewest);
        CHECK(is_colouring(known.graph, fewest_colours(known.graph)));
        CHECK(is_colouring(known.graph, dsatur(known.graph)) && dsatur(known.graph).colours == known.fewest);
        CHECK(is_colouring(known.graph, greedy_colouring(known.graph, graph_order(known.graph))));
    }
}

void test_by_hand() {
    // The path a-b-c-d. With both ends first, b and c are left with 2 and 3; in the order of the path, 2 are
    // enough.
    Graph path = graph_of("undirected\nedge a b\nedge b c\nedge c d\n");
    CHECK((greedy_colouring(path, {0, 3, 1, 2}).colour == std::vector<int>{0, 1, 2, 0}));
    CHECK((greedy_colouring(path, {0, 1, 2, 3}).colour == std::vector<int>{0, 1, 0, 1}));
    CHECK((degree_order(path) == std::vector<int>{1, 2, 0, 3}));
    for (const std::vector<int> &wrong :
         {std::vector<int>{0, 1, 2}, {0, 1, 2, 2}, {0, 1, 2, 4}, {0, 1, 2, -1}, {}})
        CHECK(throws<std::invalid_argument>([&] { greedy_colouring(path, wrong); }));

    // DSATUR on a triangle a-b-c with a tail c-d-e and a second edge d-e: c has the most neighbours, and the
    // parallel edge does not count. Then a and b see one colour, and so does d, with 1 neighbour left each: a
    // is the first. Now b sees two. d is left with one colour around it and e as a neighbour, and e goes
    // last.
    Graph tail = graph_of("directed\nedge a b\nedge b c\nedge c a\nedge c d\nedge d e\nedge d e\n");
    std::vector<int> order, saturation, uncoloured;
    Colouring result = dsatur(tail, [&](const ColouringStep &step) {
        order.push_back(step.vertex);
        saturation.push_back(step.saturation);
        uncoloured.push_back(step.uncoloured);
        CHECK(step.colours[step.vertex] >= 0);
    });
    CHECK((order == std::vector<int>{2, 0, 1, 3, 4}));
    CHECK((saturation == std::vector<int>{0, 1, 2, 1, 1}));
    CHECK((uncoloured == std::vector<int>{3, 1, 0, 1, 0}));
    CHECK((result.colour == std::vector<int>{1, 2, 0, 1, 0}) && result.colours == 3);

    // The greedy algorithm says the same things of its steps.
    saturation.clear();
    uncoloured.clear();
    greedy_colouring(tail, {0, 1, 2, 3, 4}, [&](const ColouringStep &step) {
        saturation.push_back(step.saturation);
        uncoloured.push_back(step.uncoloured);
    });
    CHECK((saturation == std::vector<int>{0, 1, 2, 1, 1}) && (uncoloured == std::vector<int>{2, 1, 1, 1, 0}));

    Graph loop = graph_of("undirected\nedge a b\nedge b b\n");
    CHECK(throws<std::invalid_argument>([&] { greedy_colouring(loop, {0, 1}); }));
    CHECK(throws<std::invalid_argument>([&] { dsatur(loop); }));
    CHECK(throws<std::invalid_argument>([&] { fewest_colours(loop); }));
    CHECK(throws<std::invalid_argument>([&] { fewest_colours(cycle(LARGEST_EXACT + 1)); }));
}

void test_random() {
    std::mt19937_64 random(125);
    constexpr int GRAPHS = 1000;
    int right = 0;
    for (int number = 0; number < GRAPHS; number++) {
        int vertices = 2 + static_cast<int>(random() % 8);
        Graph with_loops =
            random_graph(random, number % 2 == 0, vertices, static_cast<int>(random() % 25), {-5, 5});
        Graph graph(with_loops.directed());
        for (int vertex = 0; vertex < vertices; vertex++)
            graph.add_vertex(std::to_string(vertex));
        for (const Edge &edge : with_loops.edges())
            if (edge.from != edge.to)
                graph.add_edge(edge.from, edge.to);

        Colouring exact = fewest_colours(graph), saturated = dsatur(graph);
        Colouring greedy = greedy_colouring(graph, graph_order(graph));
        bool good = is_colouring(graph, exact) && is_colouring(graph, saturated) &&
                    is_colouring(graph, greedy) && exact.colours == chromatic_number(graph) &&
                    saturated.colours >= exact.colours &&
                    std::max(greedy.colours, saturated.colours) <= largest_degree(graph) + 1;
        // The vertices one colour after the other are an order where the greedy algorithm uses no more
        // colours.
        std::vector<int> order = graph_order(graph);
        std::stable_sort(order.begin(), order.end(),
                         [&](int one, int other) { return exact.colour[one] < exact.colour[other]; });
        right += good && greedy_colouring(graph, order).colours == exact.colours;
    }
    CHECK(right == GRAPHS);

    // On the graphs above DSATUR is always right, so the exact search has nothing to improve. On these it
    // has.
    constexpr int DENSE = 100;
    int misses = 0;
    right = 0;
    for (int number = 0; number < DENSE; number++) {
        Graph graph(false);
        for (int vertex = 0; vertex < 12; vertex++) {
            graph.add_vertex(std::to_string(vertex));
            for (int other = 0; other < vertex; other++)
                if (random() % 2 == 0)
                    graph.add_edge(other, vertex);
        }
        Colouring exact = fewest_colours(graph);
        right += is_colouring(graph, exact) && exact.colours == chromatic_number(graph);
        misses += dsatur(graph).colours > exact.colours;
    }
    CHECK(right == DENSE && misses > 0);

    // Larger graphs, where only the colouring itself is checked.
    right = 0;
    for (int number = 0; number < 50; number++) {
        Graph graph = random_dense_graph(random, 60 + number, {1, 1});
        right += is_colouring(graph, dsatur(graph)) &&
                 is_colouring(graph, greedy_colouring(graph, graph_order(graph))) &&
                 is_colouring(graph, greedy_colouring(graph, degree_order(graph)));
    }
    CHECK(right == 50);
}

} // namespace

void test_colouring() {
    test_known();
    test_by_hand();
    test_random();
}
