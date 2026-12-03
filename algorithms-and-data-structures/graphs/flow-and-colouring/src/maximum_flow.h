// The maximum flow between two vertices, by the Edmonds-Karp algorithm, with a minimum cut.
//
// V is the number of vertices and E the number of edges. The weight of an edge is its capacity: how much can
// go through it. A directed edge carries from its first vertex to the second one, and an undirected edge in
// either direction, but not more than its capacity in all.
#ifndef MAXIMUM_FLOW_H
#define MAXIMUM_FLOW_H

#include "graph.h"
#include "path.h"
#include <functional>
#include <vector>

// One path that the algorithm found, and what it sent along it.
struct Augmentation {
    Path path;                       // from the source to the sink
    std::vector<bool> against;       // of each edge of the path: whether a directed edge is walked backwards,
                                     // which takes back some of what it carried
    Weight amount;                   // what the path still had room for
    Weight value;                    // the flow so far, with this path
    const std::vector<Weight> &flow; // of each edge, as in MaximumFlow
};
using FlowObserver = std::function<void(const Augmentation &)>;

struct MaximumFlow {
    Weight value = 0;
    // What each edge carries, from its first vertex to the second one. It is negative when an undirected edge
    // carries the other way around.
    std::vector<Weight> flow;
    // A minimum cut. The vertices on the side of the source, which are those that the source still reaches
    // when no path to the sink is left, and the edges that go from them to the others: their capacities add
    // up to the value.
    std::vector<bool> source_side;
    std::vector<int> cut;
    int augmentations = 0;
};

// The Edmonds-Karp algorithm: while there is a path from the source to the sink with room in all of its
// edges, take one with the fewest edges, by a breadth-first search, and fill it.
//
// Throws std::invalid_argument when the two vertices are the same or do not exist, and when a capacity is
// negative. A loop carries nothing, parallel edges are filled one by one, and an edge with capacity 0 is as
// good as none. Nothing overflows: the graph limits the sum of the capacities. O(V E^2) time in a connected
// graph, and O(V + E) space.
MaximumFlow edmonds_karp(const Graph &graph, int source, int sink, const FlowObserver &observer = {});

#endif
