#include "graph_file.h"
#include <charconv>
#include <fstream>
#include <sstream>
#include <vector>

namespace {

// The largest number of vertices and of edges of the two programs that read matrices.
constexpr std::int64_t LARGEST_MATRIX = 11234;

[[noreturn]] void fail(const std::string &file_name, int line, const std::string &message) {
    throw GraphFileError(file_name + ":" + std::to_string(line) + ": " + message);
}

std::vector<std::string> split_line(const std::string &line) {
    std::istringstream stream(line);
    std::vector<std::string> words;
    for (std::string word; stream >> word && word[0] != '#';)
        words.push_back(word);
    return words;
}

Graph read_edge_list(std::istream &input, const std::string &file_name, int line_number, bool directed) {
    Graph graph(directed);
    auto vertex = [&](const std::string &name) {
        int number = graph.find_vertex(name);
        return number >= 0 ? number : graph.add_vertex(name);
    };
    for (std::string line; std::getline(input, line);) {
        line_number++;
        std::vector<std::string> words = split_line(line);
        if (words.empty())
            continue;
        if (words[0] == "vertex") {
            if (words.size() != 2)
                fail(file_name, line_number, "a vertex line is: vertex <name>, with a name without spaces");
            if (graph.find_vertex(words[1]) >= 0)
                fail(file_name, line_number,
                     "the vertex " + words[1] + " is already in the graph; remove this line");
            graph.add_vertex(words[1]);
        } else if (words[0] == "edge") {
            if (words.size() != 3 && words.size() != 4)
                fail(file_name, line_number,
                     "an edge line is: edge <from> <to> <weight>, with names without spaces");
            Weight weight = 1;
            if (words.size() == 4 && !parse_number(words[3], weight))
                fail(file_name, line_number, "the weight " + words[3] + " is not a whole number of 64 bits");
            int from = vertex(words[1]), to = vertex(words[2]);
            try {
                graph.add_edge(from, to, weight);
            } catch (const std::overflow_error &error) {
                fail(file_name, line_number, error.what());
            }
        } else {
            fail(file_name, line_number, "a line starts with vertex or edge, and this one with " + words[0]);
        }
    }
    return graph;
}

// Reads the numbers of a matrix file and keeps track of the line where each one is.
class NumberReader {
  public:
    NumberReader(std::istream &input, const std::string &file_name, int line, std::vector<std::string> words)
        : input_(input), file_name_(file_name), line_(line), words_(std::move(words)) {}

    std::int64_t next(const std::string &what) {
        while (position_ == words_.size()) {
            std::string line;
            if (!std::getline(input_, line))
                fail(file_name_, line_, "the file ends before " + what);
            line_++;
            words_ = split_line(line);
            position_ = 0;
        }
        std::int64_t number;
        if (!parse_number(words_[position_], number))
            fail(file_name_, line_,
                 words_[position_] + " is not a whole number, and " + what + " goes there");
        position_++;
        return number;
    }

    int next_size(const std::string &what) {
        std::int64_t size = next(what);
        if (size < 0 || size > LARGEST_MATRIX)
            fail(file_name_, line_, what + " has to be from 0 to " + std::to_string(LARGEST_MATRIX));
        return static_cast<int>(size);
    }

    int line() const {
        return line_;
    }

  private:
    std::istream &input_;
    const std::string &file_name_;
    int line_;
    std::vector<std::string> words_;
    std::size_t position_ = 0;
};

using Matrix = std::vector<std::vector<Weight>>;

Matrix read_rows(NumberReader &reader, int rows, int columns) {
    Matrix matrix(rows);
    for (int row = 0; row < rows; row++)
        for (int column = 0; column < columns; column++)
            matrix[row].push_back(reader.next("row " + std::to_string(row) + ", column " +
                                              std::to_string(column) + " of the matrix"));
    return matrix;
}

void add_matrix_edge(Graph &graph, int from, int to, Weight weight, const std::string &file_name) {
    try {
        graph.add_edge(from, to, weight);
    } catch (const std::overflow_error &error) {
        throw GraphFileError(file_name + ": " + error.what());
    }
}

Graph read_matrix(NumberReader reader, const std::string &file_name) {
    bool adjacency = reader.next("the kind of matrix") == 1;
    int vertices = reader.next_size("the number of vertices");
    int columns = adjacency ? vertices : reader.next_size("the number of edges");
    Matrix matrix = read_rows(reader, vertices, columns);

    Graph graph(false);
    for (int vertex = 0; vertex < vertices; vertex++)
        graph.add_vertex(std::to_string(vertex));
    if (adjacency) {
        for (int from = 0; from < vertices; from++)
            for (int to = from; to < vertices; to++) {
                if (matrix[from][to] != matrix[to][from])
                    throw GraphFileError(file_name + ": the matrix has " + std::to_string(matrix[from][to]) +
                                         " in row " + std::to_string(from) + ", column " +
                                         std::to_string(to) + " and " + std::to_string(matrix[to][from]) +
                                         " the other way around; a directed graph needs a list of edges");
                if (matrix[from][to] != 0)
                    add_matrix_edge(graph, from, to, matrix[from][to], file_name);
            }
        return graph;
    }
    for (int column = 0; column < columns; column++) {
        std::vector<int> ends;
        for (int vertex = 0; vertex < vertices; vertex++)
            if (matrix[vertex][column] != 0)
                ends.push_back(vertex);
        if (ends.size() != 2 || matrix[ends[0]][column] != matrix[ends[1]][column])
            throw GraphFileError(
                file_name + ": column " + std::to_string(column) +
                " of the incidence matrix needs the same weight in two rows, and zero in the others");
        add_matrix_edge(graph, ends[0], ends[1], matrix[ends[0]][column], file_name);
    }
    return graph;
}

} // namespace

bool parse_number(const std::string &word, std::int64_t &number) {
    const char *end = word.data() + word.size();
    auto [stopped, error] = std::from_chars(word.data(), end, number);
    return error == std::errc() && stopped == end;
}

Graph read_graph(std::istream &input, const std::string &file_name) {
    int line_number = 0;
    for (std::string line; std::getline(input, line);) {
        line_number++;
        std::vector<std::string> words = split_line(line);
        if (words.empty())
            continue;
        if (words[0] == "1" || words[0] == "2")
            return read_matrix(NumberReader(input, file_name, line_number, words), file_name);
        if (words.size() == 1 && (words[0] == "directed" || words[0] == "undirected"))
            return read_edge_list(input, file_name, line_number, words[0] == "directed");
        fail(file_name, line_number,
             "a list of edges starts with a line that says directed or undirected, and a matrix with 1 or 2");
    }
    throw GraphFileError(file_name + ": the file has no graph");
}

Graph read_graph_file(const std::string &file_name) {
    std::ifstream input(file_name);
    if (!input)
        throw GraphFileError(file_name + ": cannot open the file; check its name and the folder you are in");
    return read_graph(input, file_name);
}

void write_graph(std::ostream &output, const Graph &graph) {
    output << (graph.directed() ? "directed\n" : "undirected\n");
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        output << "vertex " << graph.name(vertex) << '\n';
    for (const Edge &edge : graph.edges())
        output << "edge " << graph.name(edge.from) << ' ' << graph.name(edge.to) << ' ' << edge.weight
               << '\n';
}
