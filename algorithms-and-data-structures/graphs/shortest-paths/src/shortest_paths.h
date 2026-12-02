// Shortest paths: Dijkstra's algorithm, the Bellman-Ford algorithm and the Floyd-Warshall algorithm.
//
// V is the number of vertices and E the number of edges. The cost of a path is the sum of the weights of its
// edges, and the path from a vertex to itself with no edges costs 0.
#ifndef SHORTEST_PATHS_H
#define SHORTEST_PATHS_H

#include "graph.h"
#include "path.h"
#include <functional>
#include <limits>
#include <vector>

// Two values that are not costs. A vertex is UNREACHABLE when no path leads to it, and UNBOUNDED when a path
// to it can go around a negative cycle: each lap makes the path cheaper, so none is the shortest.
constexpr Weight UNREACHABLE = std::numeric_limits<Weight>::max();
constexpr Weight UNBOUNDED = std::numeric_limits<Weight>::min();

inline bool is_cost(Weight value) {
    return value != UNREACHABLE && value != UNBOUNDED;
}

// What a search from one vertex did, for a program that wants to show it. `costs` are those after the step.
struct SearchStep {
    enum class Kind {
        take,      // Dijkstra took a vertex out of the heap: its cost is final
        relax,     // an edge gave a vertex a lower cost
        end_round, // Bellman-Ford went through all the edges once
    };
    Kind kind;
    int vertex; // the vertex taken or relaxed, or -1
    int edge;   // the edge that lowered the cost, or -1
    const std::vector<Weight> &costs;
};
using SearchObserver = std::function<void(const SearchStep &)>;

// The shortest paths from one vertex.
struct ShortestPaths {
    int start = 0;
    std::vector<Weight> costs;      // of each vertex: a cost, UNREACHABLE or UNBOUNDED
    std::vector<int> previous_edge; // the last edge of the path to each vertex, or -1
    Path negative_cycle;            // one that the start reaches, or empty
    int rounds = 0;                 // Bellman-Ford: how many times it went through all the edges

    // The path from the start, or an empty one when the cost of the vertex is not a cost. O(V).
    Path path_to(const Graph &graph, int vertex) const;
};

// Dijkstra's algorithm, with the binary heap of data-structures/heap. No weight can be negative, anywhere in
// the graph: std::invalid_argument names the first edge with a negative one.
// O((V + E) log V) time and O(V + E) space.
ShortestPaths dijkstra(const Graph &graph, int start, const SearchObserver &observer = {});

// The Bellman-Ford algorithm. The weights can be negative. When the start reaches a negative cycle,
// `negative_cycle` is one of them, and the vertices that these cycles reach are UNBOUNDED; the costs of the
// others are right. A negative cycle that the start does not reach changes nothing.
// O(V E) time, and O(V) space.
//
// In an undirected graph an edge with a negative weight is a negative cycle by itself: go and come back.
ShortestPaths bellman_ford(const Graph &graph, int start, const SearchObserver &observer = {});

// The shortest paths between every pair of vertices.
class AllPairs {
  public:
    AllPairs() = default;
    explicit AllPairs(const Graph &graph);

    Weight cost(int from, int to) const {
        return costs_[index(from, to)];
    }
    // The path, or an empty one when cost(from, to) is not a cost. O(V).
    Path path(const Graph &graph, int from, int to) const;

    // Whether the graph has a negative cycle anywhere. A vertex is on one, or on a closed walk that goes
    // around one, exactly when its cost to itself is UNBOUNDED.
    bool has_negative_cycle() const;

    // Lets the paths go through one more vertex. floyd_warshall() calls it for each vertex, in order.
    void allow_intermediate(int middle);

  private:
    std::size_t index(int from, int to) const {
        return static_cast<std::size_t>(from) * vertices_ + to;
    }
    int vertices_ = 0;
    std::vector<Weight> costs_;   // row by row
    std::vector<int> first_edge_; // the first edge of each path, or -1
};
using MatrixObserver = std::function<void(int middle, const AllPairs &)>;

// The Floyd-Warshall algorithm. The weights can be negative; a pair is UNBOUNDED when a path between the two
// can go around a negative cycle, and the other pairs are right. The observer gets the matrix of the edges,
// with -1 as the middle vertex, and then the matrix after each vertex. O(V^3) time and O(V^2) space.
AllPairs floyd_warshall(const Graph &graph, const MatrixObserver &observer = {});

#endif
