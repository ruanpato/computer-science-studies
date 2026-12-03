#include "comparison.h"
#include "colouring.h"
#include "console.h"
#include "graph.h"
#include <array>
#include <iostream>
#include <random>
#include <string>

namespace {

constexpr int GRAPHS = 100;

// A graph where each pair of vertices has an edge with a probability, in hundredths. The numbers come
// straight from the generator, which is the same everywhere, and not from a distribution of the library,
// which is not.
Graph random_simple_graph(std::mt19937_64 &random, int vertices, unsigned hundredths) {
    Graph graph(false);
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_vertex(std::to_string(vertex));
    for (int from = 0; from < vertices; from++)
        for (int to = from + 1; to < vertices; to++)
            if (random() % 100 < hundredths)
                graph.add_edge(from, to);
    return graph;
}

std::string average(int sum) {
    static_assert(GRAPHS == 100, "the sum has two more digits than the average");
    std::string digits = std::to_string(sum % GRAPHS);
    return std::to_string(sum / GRAPHS) + '.' + (digits.size() == 1 ? "0" : "") + digits;
}

} // namespace

bool compare_colourings(const std::vector<int> &sizes, std::uint64_t seed) {
    bool possible = true;
    std::mt19937_64 random(seed);
    for (unsigned hundredths : {10U, 50U, 90U}) {
        std::cout << title(std::to_string(hundredths) + "% of the pairs of vertices have an edge") << "\n\n";
        std::vector<std::vector<std::string>> rows{{"vertices", "greedy", "greedy by degree", "DSATUR",
                                                    "fewest", "DSATUR beats greedy", "ties", "loses"}};
        for (int size : sizes) {
            std::array<int, 4> colours{};
            int wins = 0, ties = 0;
            for (int number = 0; number < GRAPHS; number++) {
                Graph graph = random_simple_graph(random, size, hundredths);
                int greedy = greedy_colouring(graph, graph_order(graph)).colours;
                int by_degree = greedy_colouring(graph, degree_order(graph)).colours;
                int saturated = dsatur(graph).colours;
                colours[0] += greedy;
                colours[1] += by_degree;
                colours[2] += saturated;
                wins += saturated < greedy;
                ties += saturated == greedy;
                if (size <= EXACT_SIZE) {
                    int fewest = fewest_colours(graph).colours;
                    colours[3] += fewest;
                    possible = possible && fewest <= greedy && fewest <= by_degree && fewest <= saturated;
                }
            }
            rows.push_back({std::to_string(size), average(colours[0]), average(colours[1]),
                            average(colours[2]), size <= EXACT_SIZE ? average(colours[3]) : "",
                            std::to_string(wins), std::to_string(ties),
                            std::to_string(GRAPHS - wins - ties)});
        }
        print_table(rows, "rrrrrrrr");
        std::cout << '\n';
    }
    std::cout
        << "Colours, on average over " << GRAPHS
        << " random graphs for each row, the same for every column. greedy takes the\n"
           "vertices as they come, and greedy by degree starts with those that have the most neighbours.\n"
           "fewest is the exact search, up to "
        << EXACT_SIZE << " vertices. The last three columns count graphs.\n";
    if (!possible)
        std::cout << warning("A colouring has fewer colours than the fewest possible, and it should not.")
                  << '\n';
    return possible;
}
