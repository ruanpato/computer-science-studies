// Breadth-first and depth-first search, with an observer that is told about each step.
//
// Both look at the neighbours of a vertex in the order of their numbers, as graph-search does, and follow a
// directed edge only forwards. A graph can be in several pieces: what the start does not reach stays out.
#ifndef SEARCH_H
#define SEARCH_H

#include "graph.h"
#include <functional>
#include <vector>

struct SearchEvent {
    enum class Kind {
        reach, // the first time at a vertex, through `edge`, which is -1 for the start
        visit, // breadth-first: the vertex came out of the queue
        skip,  // `edge` leads from this vertex to one that was already reached, so it is not in the tree
        leave, // all the edges of the vertex were looked at
    };
    Kind kind;
    int vertex;
    int edge;
};
using SearchEventObserver = std::function<void(const SearchEvent &)>;

struct SearchTree {
    std::vector<int> order;         // the vertices in the order in which they were reached
    std::vector<int> previous_edge; // the edge of the tree that leads to each vertex, or -1
    std::vector<int> depth;         // how many edges of the tree lead to it, or -1 when it was not reached
};

// With a queue: the depth of a vertex is the smallest number of edges from the start. O(V + E log E), where
// the logarithm comes from sorting the neighbours.
SearchTree breadth_first(const Graph &graph, int start, const SearchEventObserver &observer = {});

// With a stack of its own, so that a long path does not exhaust the one of the program. It goes as deep as it
// can before it looks at the next neighbour. O(V + E log E).
SearchTree depth_first(const Graph &graph, int start, const SearchEventObserver &observer = {});

#endif
