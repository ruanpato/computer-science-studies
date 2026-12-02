// A weighted graph: the edges in the order in which they were added, and for each vertex the list of the
// edges that leave it. An undirected edge is in the lists of both of its vertices.
//
// The vertices are numbered from 0 and have names. Loops, parallel edges and weights of zero or less are all
// allowed; what each algorithm makes of them is in its own header.
#ifndef GRAPH_H
#define GRAPH_H

#include <cstdint>
#include <limits>
#include <string>
#include <unordered_map>
#include <vector>

using Weight = std::int64_t;

// The sum of the absolute values of all the weights of a graph stays at or below this number. A path that
// does not repeat edges then costs at most this much, in either direction, and two such costs can be added
// without leaving the 64 bits or touching the two values that stand for "no path" and "no lower bound".
constexpr Weight LARGEST_TOTAL_WEIGHT = (Weight{1} << 62) - 1;

struct Edge {
    int from;
    int to;
    Weight weight;
};

// One edge as seen from the vertex whose list it is in.
struct Arc {
    int to;
    int edge; // its position in Graph::edges()
    Weight weight;
};

class Graph {
  public:
    explicit Graph(bool directed) : directed_(directed) {}

    // Adds a vertex and returns its number. Throws std::invalid_argument when the name is taken.
    int add_vertex(const std::string &name);

    // Adds an edge and returns its number. Throws std::invalid_argument when a vertex does not exist, and
    // std::overflow_error when the total weight would go over LARGEST_TOTAL_WEIGHT.
    int add_edge(int from, int to, Weight weight = 1);

    // The number of the vertex with a name, or -1.
    int find_vertex(const std::string &name) const;

    bool directed() const {
        return directed_;
    }
    int vertex_count() const {
        return static_cast<int>(names_.size());
    }
    int edge_count() const {
        return static_cast<int>(edges_.size());
    }
    const std::string &name(int vertex) const {
        return names_.at(vertex);
    }
    const std::vector<Edge> &edges() const {
        return edges_;
    }
    const std::vector<Arc> &arcs_from(int vertex) const {
        return arcs_[vertex];
    }
    // The sum of the absolute values of the weights.
    Weight total_weight() const {
        return total_weight_;
    }

    // The vertex at the other end of an edge of this vertex. For a loop it is the same vertex.
    int other_end(int edge, int vertex) const {
        return edges_[edge].from == vertex ? edges_[edge].to : edges_[edge].from;
    }

  private:
    bool directed_;
    std::vector<std::string> names_;
    std::unordered_map<std::string, int> numbers_;
    std::vector<Edge> edges_;
    std::vector<std::vector<Arc>> arcs_;
    Weight total_weight_ = 0;
};

#endif
