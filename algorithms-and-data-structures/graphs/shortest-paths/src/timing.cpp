#include "timing.h"
#include "console.h"
#include "random_graph.h"
#include "shortest_paths.h"
#include <algorithm>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <sstream>

namespace {

constexpr int REPETITIONS = 5;

// The median of the times of a few runs, in milliseconds.
template <typename Task> double milliseconds(Task task) {
    std::vector<double> times;
    for (int run = 0; run < REPETITIONS; run++) {
        auto start = std::chrono::steady_clock::now();
        task();
        std::chrono::duration<double, std::milli> elapsed = std::chrono::steady_clock::now() - start;
        times.push_back(elapsed.count());
    }
    std::nth_element(times.begin(), times.begin() + REPETITIONS / 2, times.end());
    return times[REPETITIONS / 2];
}

std::string three_decimals(double number) {
    std::ostringstream text;
    text << std::fixed << std::setprecision(3) << number;
    return text.str();
}

// Each round of Bellman-Ford gets one vertex further, because it sees the edge to the next one before the
// cost of its start goes down.
Graph backwards_path(int vertices) {
    Graph graph(true);
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_vertex(std::to_string(vertex));
    for (int vertex = vertices - 1; vertex > 0; vertex--)
        graph.add_edge(vertex - 1, vertex);
    return graph;
}

std::vector<std::string> time_graph(const Graph &graph, bool &agree) {
    int vertices = graph.vertex_count();
    ShortestPaths by_dijkstra, by_bellman_ford;
    double one_dijkstra = milliseconds([&] { by_dijkstra = dijkstra(graph, 0); });
    double one_bellman_ford = milliseconds([&] { by_bellman_ford = bellman_ford(graph, 0); });

    std::vector<ShortestPaths> from_each(vertices);
    AllPairs by_floyd_warshall;
    double all_dijkstra = milliseconds([&] {
        for (int start = 0; start < vertices; start++)
            from_each[start] = dijkstra(graph, start);
    });
    double all_floyd_warshall = milliseconds([&] { by_floyd_warshall = floyd_warshall(graph); });

    agree = agree && by_dijkstra.costs == by_bellman_ford.costs;
    for (int from = 0; from < vertices; from++)
        for (int to = 0; to < vertices; to++)
            agree = agree && from_each[from].costs[to] == by_floyd_warshall.cost(from, to);

    return {std::to_string(vertices),
            std::to_string(graph.edge_count()),
            three_decimals(one_dijkstra),
            three_decimals(one_bellman_ford),
            std::to_string(by_bellman_ford.rounds),
            three_decimals(all_dijkstra),
            three_decimals(all_floyd_warshall)};
}

} // namespace

bool compare_times(const std::vector<int> &sizes, std::uint64_t seed) {
    constexpr WeightRange WEIGHTS{1, 1000};
    bool agree = true;
    std::mt19937_64 random(seed);
    auto table = [&](const std::string &name, auto graph_with) {
        std::cout << title(name) << "\n\n";
        std::vector<std::vector<std::string>> rows{{"vertices", "edges", "one: Dijkstra", "one: Bellman-Ford",
                                                    "rounds", "all: Dijkstra", "all: Floyd-Warshall"}};
        for (int size : sizes)
            rows.push_back(time_graph(graph_with(size), agree));
        print_table(rows, "rrrrrrr");
        std::cout << '\n';
    };
    table("Sparse: four edges for each vertex",
          [&](int size) { return random_graph(random, true, size, 4 * size, WEIGHTS); });
    table("Dense: half of the pairs of vertices have an edge",
          [&](int size) { return random_dense_graph(random, size, WEIGHTS); });
    table("The worst case of Bellman-Ford: a single path, with its last edge first", backwards_path);

    std::cout
        << "Milliseconds, median of " << REPETITIONS
        << " runs, for directed graphs; the weights of the random ones are from 1 to 1000.\n"
           "one: the paths from one vertex. all: the paths between every pair, which Dijkstra's algorithm\n"
           "finds from one vertex at a time. rounds: how many times Bellman-Ford went through the edges.\n";
    if (!agree)
        std::cout << warning("The algorithms do not agree on a cost, and they should.") << '\n';
    return agree;
}
