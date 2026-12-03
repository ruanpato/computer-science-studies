// The largest matching of a bipartite graph, solved as a maximum flow.
#ifndef MATCHING_H
#define MATCHING_H

#include "graph.h"
#include "path.h"
#include <vector>

// The two sides of a graph, such that every edge goes from one to the other. The first vertex of each
// connected component is on the left.
struct TwoSides {
    std::vector<bool> left; // of each vertex; empty when there are no two sides
    Path odd_cycle;         // one cycle with an odd number of edges, when there are none. A loop is one.
};

// A breadth-first search from each component. The directions of the edges do not count. O(V + E).
TwoSides two_sides(const Graph &graph);

struct Matching {
    std::vector<int> edges; // no two of them share a vertex, and there is no larger set like this one
    // As many vertices as there are edges in the matching, such that every edge of the graph has one of them.
    // Two edges of a matching never share a vertex, so this is the proof that no matching is larger.
    std::vector<int> cover;
};

// The matching, by a flow where each vertex can be used once. Throws std::invalid_argument when the sides are
// not those of a bipartite graph. The weights and the directions of the edges do not count. O(V E) time in a
// connected graph: each path of the flow adds one edge to the matching.
Matching largest_matching(const Graph &graph, const std::vector<bool> &left);

#endif
