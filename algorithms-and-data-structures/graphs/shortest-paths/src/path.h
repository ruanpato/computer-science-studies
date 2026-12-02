// A path or a cycle of a graph, as the algorithms return it.
#ifndef PATH_H
#define PATH_H

#include "graph.h"
#include <vector>

// Edge i goes from vertex i to vertex i + 1, so there is one vertex more than there are edges; the first and
// the last vertex of a cycle are the same. No vertices mean that there is no path.
struct Path {
    std::vector<int> vertices;
    std::vector<int> edges;

    bool empty() const {
        return vertices.empty();
    }
    Weight cost(const Graph &graph) const;
};

// Follows the previous edge of each vertex back from `vertex` until it goes around a cycle, and returns that
// cycle in the direction of the edges. The caller makes sure that the way back does not end. O(V).
Path cycle_behind(const Graph &graph, const std::vector<int> &previous_edge, int vertex);

#endif
