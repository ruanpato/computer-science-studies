// Runs an algorithm and keeps a drawing of each of its steps.
#ifndef RUNS_H
#define RUNS_H

#include "drawing.h"
#include "search.h"
#include "shortest_paths.h"
#include "spanning_tree.h"
#include <stdexcept>

// Larger graphs and longer runs do not fit a drawing that a person can follow.
constexpr int LARGEST_VERTICES = 100;
constexpr int LARGEST_EDGES = 300;
constexpr std::size_t LARGEST_STEPS = 999;

class TooLarge : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

// What an algorithm returned, and the drawings of how it got there. All the functions below throw TooLarge
// for a graph or a run over the limits.
template <typename Result> struct Run {
    Result result;
    Sequence sequence;
};

Run<SearchTree> draw_breadth_first(const Graph &graph, int start);
Run<SearchTree> draw_depth_first(const Graph &graph, int start);
Run<SpanningTree> draw_prim(const Graph &graph, int start);
Run<SpanningTree> draw_kruskal(const Graph &graph);

// The last drawing has the shortest path from one vertex to another, or the negative cycle that leaves it
// without one. The drawings before it, one for each step of the algorithm, are optional.
Run<ShortestPaths> draw_path(const Graph &graph, int start, int end, bool by_bellman_ford, bool all_steps);

#endif
