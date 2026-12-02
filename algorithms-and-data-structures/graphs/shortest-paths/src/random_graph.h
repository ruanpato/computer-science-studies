// Random graphs for the tests and for the timing comparison.
#ifndef RANDOM_GRAPH_H
#define RANDOM_GRAPH_H

#include "graph.h"
#include <random>

struct WeightRange {
    Weight smallest;
    Weight largest;
};

// Vertices named by their numbers, and edges between any two of them, so that loops and parallel edges appear
// too.
Graph random_graph(std::mt19937_64 &random, bool directed, int vertices, int edges, WeightRange weights);

// A directed graph where each ordered pair of different vertices has an edge with probability one half.
Graph random_dense_graph(std::mt19937_64 &random, int vertices, WeightRange weights);

#endif
