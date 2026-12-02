// Reading and writing graphs. There are two kinds of file, told apart by their first word.
//
// The list of edges is the format of this work, one thing per line, and what follows a # is a comment:
//
//     directed                     or undirected; the first line
//     vertex <name>                a vertex
//     edge <from> <to> <weight>    an edge; the weight is a whole number, and 1 when it is missing
//
// A name is any word without spaces that does not start with #. The vertices are numbered in the order in
// which they appear; an edge adds the ones that have no line of their own yet, so a vertex line is needed
// only for a vertex without edges or to choose the order.
//
// The matrix is what graph-search and minimum-spanning-tree read: a 1, the number of vertices and the rows of
// an adjacency matrix, or a 2, the numbers of vertices and of edges and the rows of an incidence matrix. A
// zero is no edge, the graph is undirected and the vertices are named by their numbers. What comes after the
// matrix is the session typed in those programs, and is not read.
#ifndef GRAPH_FILE_H
#define GRAPH_FILE_H

#include "graph.h"
#include <iosfwd>
#include <stdexcept>
#include <string>

// The message says the file, the line when there is one, and what to change.
class GraphFileError : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

Graph read_graph(std::istream &input, const std::string &file_name);
Graph read_graph_file(const std::string &file_name);

// Writes a list of edges, with a line for every vertex and the weight of every edge.
void write_graph(std::ostream &output, const Graph &graph);

// Reads a whole number that takes up the whole word. Returns false for anything else, and for a number that
// does not fit in 64 bits.
bool parse_number(const std::string &word, std::int64_t &number);

#endif
