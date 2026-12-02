#include "../src/graph_file.h"
#include "check.h"
#include <sstream>

namespace {

Graph read(const std::string &text) {
    std::istringstream input(text);
    return read_graph(input, "test");
}

std::string written(const Graph &graph) {
    std::ostringstream output;
    write_graph(output, graph);
    return output.str();
}

// Whether the text is refused with a message that has a piece of text in it.
bool refused(const std::string &text, const std::string &piece) {
    try {
        read(text);
    } catch (const GraphFileError &error) {
        if (std::string(error.what()).find(piece) != std::string::npos)
            return true;
        std::cout << "        the message was: " << error.what() << '\n';
    }
    return false;
}

void test_edge_lists() {
    // Comments, empty lines, Windows line endings, a vertex without edges, a weight that is missing.
    Graph graph =
        read("# a farm\n\ndirected\r\nvertex pond # ducks\r\nedge barn pond -3\nedge pond barn\nvertex moon");
    CHECK(graph.directed());
    CHECK(graph.vertex_count() == 3 && graph.name(0) == "pond" && graph.name(1) == "barn" &&
          graph.name(2) == "moon");
    CHECK(graph.edge_count() == 2 && graph.edges()[0].weight == -3 && graph.edges()[1].weight == 1);

    std::string text =
        "undirected\nvertex pond\nvertex barn\nedge barn pond -3\nedge barn barn 0\nedge pond barn 12\n";
    CHECK(written(read(text)) == text);
    CHECK(read("directed").vertex_count() == 0);

    CHECK(refused("", "test: the file has no graph"));
    CHECK(refused("# only a comment\n", "has no graph"));
    CHECK(refused("edge a b 1\n", "test:1: a list of edges starts with"));
    CHECK(refused("directed\nvertex a\nvertex a\n", "test:3: the vertex a is already"));
    CHECK(refused("directed\nvertex the barn\n", "test:2: a vertex line is"));
    CHECK(refused("directed\nedge a\n", "test:2: an edge line is"));
    CHECK(refused("directed\nedge a b 1 2\n", "test:2: an edge line is"));
    CHECK(refused("directed\nedge a b 2.5\n", "the weight 2.5 is not a whole number"));
    CHECK(refused("directed\nedge a b 99999999999999999999\n", "is not a whole number of 64 bits"));
    CHECK(refused("directed\nedge a b " + std::to_string(LARGEST_TOTAL_WEIGHT) + "\nedge a b 1\n",
                  "test:3: the weights"));
    CHECK(refused("directed\nroad a b 1\n", "this one with road"));
}

void test_matrices() {
    // The same graph in the three forms: 0-1 of weight 7, 0-2 of weight 5, 1-2 of weight 8, and nothing to 3.
    std::string list =
        "undirected\nvertex 0\nvertex 1\nvertex 2\nvertex 3\nedge 0 1 7\nedge 0 2 5\nedge 1 2 8\n";
    CHECK(written(read("1\n4\n0 7 5 0\n7 0 8 0\n5 8 0 0\n0 0 0 0\n2 0 3 0\n")) == list);
    CHECK(written(read("2\n4\n3\n7 5 0\n7 0 8\n0 5 8\n0 0 0\n")) == list);
    CHECK(read("1 1 4").edges()[0].from == 0); // a loop, on the diagonal, and the matrix on one line
    CHECK(read("1 0").vertex_count() == 0);

    CHECK(refused("1\n2\n0 1\n", "test:3: the file ends before row 1, column 0 of the matrix"));
    CHECK(refused("1\n2\n0 x\n1 0\n",
                  "test:3: x is not a whole number, and row 0, column 1 of the matrix goes there"));
    CHECK(refused("1\n2\n0 1\n2 0\n", "the matrix has 1 in row 0, column 1 and 2 the other way around"));
    CHECK(refused("1\n-2\n", "the number of vertices has to be from 0 to 11234"));
    CHECK(refused("2\n2\n99999\n", "the number of edges has to be from 0 to 11234"));
    CHECK(refused("2\n3\n1\n4\n4\n4\n", "column 0 of the incidence matrix"));
    CHECK(refused("2\n2\n1\n4\n5\n", "column 0 of the incidence matrix"));
    CHECK(refused("2\n2\n1\n4\n0\n", "column 0 of the incidence matrix"));
    CHECK(refused("1\n2\n0 " + std::to_string(LARGEST_TOTAL_WEIGHT + 1) + "\n" +
                      std::to_string(LARGEST_TOTAL_WEIGHT + 1) + " 0\n",
                  "test: the weights are too large"));
}

} // namespace

void test_graph_file() {
    test_edge_lists();
    test_matrices();
    CHECK(throws<GraphFileError>([] { read_graph_file("no/such.graph"); }));
}
