// Colours for the vertices of a graph, such that no edge joins two vertices of the same colour.
//
// V is the number of vertices, E the number of edges and k the number of colours used. The weights and the
// directions of the edges do not count, and parallel edges count once. A loop joins a vertex to itself, so a
// graph with one cannot be coloured, and every function here throws std::invalid_argument and names the
// vertex.
#ifndef COLOURING_H
#define COLOURING_H

#include "graph.h"
#include <functional>
#include <vector>

struct Colouring {
    std::vector<int> colour; // of each vertex, from 0
    int colours = 0;         // how many are used
};

// What an algorithm did, for a program that wants to show it.
struct ColouringStep {
    int vertex;
    int saturation;                  // how many colours its neighbours had
    int uncoloured;                  // how many neighbours had no colour yet
    const std::vector<int> &colours; // of each vertex, with this one; -1 for one that has none yet
};
using ColouringObserver = std::function<void(const ColouringStep &)>;

// Gives each vertex, in a given order, the first colour that none of its neighbours has. `order` has every
// vertex once, or std::invalid_argument is thrown. It uses at most one colour more than the largest number of
// neighbours, and some order leads to the fewest colours possible. O(V + E) time and space.
Colouring greedy_colouring(const Graph &graph, const std::vector<int> &order,
                           const ColouringObserver &observer = {});

// The vertices in the order of the graph, and from the one with the most neighbours to the one with the
// fewest.
std::vector<int> graph_order(const Graph &graph);
std::vector<int> degree_order(const Graph &graph);

// DSATUR: the same, but the next vertex is chosen at each step. It is the one whose neighbours have the most
// different colours, its saturation degree; among those, the one with the most neighbours still without a
// colour; and then the first one of the graph. It finds two colours whenever two are enough. O(V^2 + E) time
// and O(V k + E) space.
Colouring dsatur(const Graph &graph, const ColouringObserver &observer = {});

// The fewest colours of all. It tries every colour that can make sense for each vertex, in the order of
// DSATUR, and gives up a branch when it is not better than what is known. The time can grow exponentially, so
// std::invalid_argument is thrown for a graph with more than LARGEST_EXACT vertices.
constexpr int LARGEST_EXACT = 60;
Colouring fewest_colours(const Graph &graph);

#endif
