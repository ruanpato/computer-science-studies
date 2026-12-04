// Graphs in DOT, the language of Graphviz, with a style for what an algorithm did with each vertex and edge.
//
// A sequence is one run of an algorithm: a drawing per step, all of the same graph. Nothing that changes from
// one step to the next changes the size of a vertex, so Graphviz puts everything in the same place in all of
// them, and the steps can be shown one after the other like the frames of a film.
#ifndef DRAWING_H
#define DRAWING_H

#include "graph.h"
#include <iosfwd>
#include <string>
#include <utility>
#include <vector>

enum class VertexStyle {
    unseen,   // the algorithm was not there yet
    waiting,  // it is in the queue, on the stack or has a cost that can still go down
    current,  // this step is about it
    visited,  // the algorithm is done with it
    selected, // it is in the answer
};
enum class EdgeStyle {
    plain,    // nothing happened to it yet
    waiting,  // it can be the next one to be chosen
    current,  // this step is about it
    tree,     // it is in the tree so far
    rejected, // the algorithm looked at it and does not use it
    selected, // it is in the answer
};

// The name of a style, which is also its class in the DOT and SVG files.
std::string style_name(VertexStyle style);
std::string style_name(EdgeStyle style);

// For an undirected edge, instead of the vertex that it was followed to.
constexpr int NO_HEAD = -1, BOTH_HEADS = -2;

struct Drawing {
    std::string caption;
    std::vector<VertexStyle> vertices;
    std::vector<EdgeStyle> edges;
    std::vector<std::string> notes; // a second line for each vertex, such as its cost; it can be empty
    std::vector<int> heads; // for an undirected edge, the vertex that it was followed to, or one of these two
};

struct Sequence {
    std::string title;
    std::vector<std::pair<VertexStyle, std::string>> vertex_legend; // what each style means here
    std::vector<std::pair<EdgeStyle, std::string>> edge_legend;
    bool weights = false; // whether the edges show theirs
    std::vector<Drawing> steps;
};

// Writes one step. The first two lines are comments with the title and with the number and the caption of the
// step. Vertex i is the node v<i> and edge i has the id e<i>, as their names can have any character.
void write_dot(std::ostream &output, const Graph &graph, const Sequence &sequence, std::size_t step);

// Writes each step into a folder as frame-000.dot, frame-001.dot and so on, and returns how many. It creates
// the folder when it is missing, and removes from it the frames and the page of an earlier run. Throws
// std::runtime_error when the folder or a file cannot be written.
std::size_t write_frames(const std::string &folder, const Graph &graph, const Sequence &sequence);

#endif
