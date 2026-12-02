// Topological sort: the vertices of a directed graph in an order where every edge goes forward. It exists
// exactly when the graph has no cycle; when there is one, both algorithms return a cycle instead of an order.
#ifndef TOPOLOGICAL_SORT_H
#define TOPOLOGICAL_SORT_H

#include "graph.h"
#include "path.h"
#include <functional>
#include <vector>

struct TopologicalOrder {
    std::vector<int> order; // every vertex once, or empty when there is a cycle
    Path cycle;             // empty when there is an order
};

// What a sort did, for a program that wants to show it.
struct SortStep {
    enum class Kind {
        take,  // Kahn took a vertex out of the queue and put it in the order
        enter, // the depth-first search went into a vertex
        leave, // the depth-first search is done with everything after a vertex
    };
    Kind kind;
    int vertex;
    std::vector<int> waiting; // the queue of Kahn's algorithm, or the path of the search from its root
};
using SortObserver = std::function<void(const SortStep &)>;

// Both throw std::invalid_argument when the graph is undirected, and take O(V + E) time and space.

// Kahn's algorithm: take a vertex that no remaining edge enters, remove its edges, and go on. The vertices
// that are free at the same time come out in the order in which they became free.
TopologicalOrder sort_by_kahn(const Graph &graph, const SortObserver &observer = {});

// By depth-first search: a vertex goes in front of everything that the search finished before it. The search
// keeps its own stack, so a long path does not overflow the one of the program.
TopologicalOrder sort_by_depth_first_search(const Graph &graph, const SortObserver &observer = {});

#endif
