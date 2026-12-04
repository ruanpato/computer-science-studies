// Minimum spanning trees by Prim's and by Kruskal's algorithm, with an observer that is told about each step.
//
// The graph has to be undirected: std::invalid_argument says so. Loops are never chosen, parallel edges and
// negative weights are fine. Edges with the same weight are taken in the order of minimum-spanning-tree, so
// that both programs choose the same ones.
#ifndef SPANNING_TREE_H
#define SPANNING_TREE_H

#include "graph.h"
#include <functional>
#include <vector>

struct TreeEvent {
    int edge;
    bool chosen; // Kruskal: false when the edge would close a cycle
    int vertex;  // Prim: the vertex that the edge brings into the tree; Kruskal: -1
};
using TreeObserver = std::function<void(const TreeEvent &)>;

struct SpanningTree {
    std::vector<int> edges; // in the order in which they were chosen
    Weight cost = 0;
};

// Grows one tree from a vertex. In a graph in several pieces it covers the piece of the start. O(E log E).
SpanningTree prim(const Graph &graph, int start, const TreeObserver &observer = {});

// Goes through all the edges from the lightest to the heaviest, and takes those that join two trees, so a
// graph in several pieces gets a tree for each. O(E log E).
SpanningTree kruskal(const Graph &graph, const TreeObserver &observer = {});

#endif
