// The command line of the work: reads a graph file, runs an algorithm on it and shows the result, and the
// steps when they are asked for. `shortest_paths help` lists the commands.
#include "console.h"
#include "graph_file.h"
#include "shortest_paths.h"
#include "timing.h"
#include "topological_sort.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>

namespace {

enum ExitCode { ANSWER = 0, NO_ANSWER = 1, WRONG_USE = 2 };

const char *const HELP = R"(Usage: shortest_paths <command> [<file> ...] [options]

  path <file> <from> [<to>]   the shortest path between two vertices, or from one to every other
  matrix <file>               the cost between every pair of vertices, by the Floyd-Warshall algorithm
  sort <file>                 the vertices in an order where every edge goes forward
  show <file>                 the graph: each vertex and the edges that leave it
  convert <file>              the graph as a list of edges, also when the file has a matrix
  times [<vertices> ...]      a timing comparison; without sizes, with 50, 100, 200 and 400 vertices
  help                        this text

Options
  --algorithm <name>   path: dijkstra, bellman-ford or floyd-warshall. Without it, Dijkstra's when no weight
                       is negative, and Bellman-Ford when one is.
                       sort: kahn or dfs. Without it, both.
  --steps              path, matrix and sort: also what the algorithm does at each step
  --tsv                matrix: one line for each pair with a path, <from> <to> <cost>, separated by tabs
  --seed <number>      times: the seed of the random graphs, 79 without it
  --no-color           no colours; the NO_COLOR variable does the same

It ends with 0 when there is an answer, with 1 when there is none (no path, a negative cycle, or a cycle in a
sort) and with 2 when the command or the file is wrong. The formats of the files are in the README.
)";

// What is wrong with the command line. main() adds how to get help.
class UsageError : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

struct Options {
    std::vector<std::string> words; // the command and what follows it, without the options
    std::string algorithm;
    bool steps = false;
    bool tsv = false;
    std::int64_t seed = 79;
    bool no_color = false;
    std::vector<std::string> used; // the options that only some commands take
};

Options parse_options(const std::vector<std::string> &arguments) {
    Options options;
    for (std::size_t i = 0; i < arguments.size(); i++) {
        const std::string &word = arguments[i];
        auto value = [&] {
            if (i + 1 == arguments.size())
                throw UsageError(word + " needs a value after it");
            return arguments[++i];
        };
        if (word == "--no-color") {
            options.no_color = true;
            continue;
        }
        if (word == "--help" || word == "-h") {
            options.words.insert(options.words.begin(), "help");
            continue;
        }
        if (word.size() < 2 || word.compare(0, 2, "--") != 0) {
            options.words.push_back(word);
            continue;
        }
        options.used.push_back(word);
        if (word == "--steps")
            options.steps = true;
        else if (word == "--tsv")
            options.tsv = true;
        else if (word == "--algorithm")
            options.algorithm = value();
        else if (word == "--seed") {
            if (!parse_number(value(), options.seed))
                throw UsageError("--seed needs a whole number after it");
        } else
            throw UsageError("there is no option " + word);
    }
    return options;
}

// Stops when the command has too few or too many words, or an option of another command.
void check_command(const Options &options, std::size_t fewest, std::size_t most, const std::string &usage,
                   const std::vector<std::string> &allowed) {
    std::size_t words = options.words.size() - 1;
    if (words < fewest || words > most)
        throw UsageError("the command is: shortest_paths " + usage);
    for (const std::string &option : options.used)
        if (std::find(allowed.begin(), allowed.end(), option) == allowed.end())
            throw UsageError("the command " + options.words[0] + " does not take " + option);
}

int vertex_named(const Graph &graph, const std::string &name, const std::string &file) {
    int vertex = graph.find_vertex(name);
    if (vertex >= 0)
        return vertex;
    constexpr int SHOWN = 12;
    std::string names;
    for (int other = 0; other < std::min(graph.vertex_count(), SHOWN); other++)
        names += (other > 0 ? ", " : "") + graph.name(other);
    if (graph.vertex_count() > SHOWN)
        names += " and " + std::to_string(graph.vertex_count() - SHOWN) + " more";
    throw UsageError(file + " has no vertex " + name + "; it has " + (names.empty() ? "none" : names));
}

std::string cost_text(Weight cost) {
    return cost == UNREACHABLE ? "-" : cost == UNBOUNDED ? "-inf" : std::to_string(cost);
}

std::string join(const Graph &graph, const std::vector<int> &vertices, const std::string &separator) {
    std::string text;
    for (int vertex : vertices)
        text += (text.empty() ? "" : separator) + graph.name(vertex);
    return text;
}

// The result of any of the three algorithms, from one vertex.
struct Answer {
    std::string algorithm;
    std::vector<Weight> costs;
    std::vector<Path> paths;
    Path negative_cycle;
};

// Dijkstra: a row for each vertex that comes out of the heap, with the costs that its edges lower.
ShortestPaths dijkstra_in_steps(const Graph &graph, int start) {
    std::vector<std::vector<std::string>> rows{{"step", "taken", "cost", "lowers"}};
    ShortestPaths result = dijkstra(graph, start, [&](const SearchStep &step) {
        if (step.kind == SearchStep::Kind::take)
            rows.push_back({std::to_string(rows.size()), graph.name(step.vertex),
                            cost_text(step.costs[step.vertex]), ""});
        else
            rows.back()[3] += (rows.back()[3].empty() ? "" : ", ") + graph.name(step.vertex) + " to " +
                              cost_text(step.costs[step.vertex]);
    });
    print_table(rows, "rlrl");
    std::cout << '\n';
    return result;
}

// Bellman-Ford: a row for each time that it goes through the edges, with the costs that they lower.
ShortestPaths bellman_ford_in_steps(const Graph &graph, int start) {
    std::vector<std::vector<std::string>> rows{{"round", "lowers"}};
    std::string lowered;
    ShortestPaths result = bellman_ford(graph, start, [&](const SearchStep &step) {
        if (step.kind == SearchStep::Kind::relax) {
            lowered += (lowered.empty() ? "" : ", ") + graph.name(step.vertex) + " to " +
                       cost_text(step.costs[step.vertex]);
        } else {
            rows.push_back(
                {std::to_string(rows.size()), lowered.empty() ? "nothing: every cost is final" : lowered});
            lowered.clear();
        }
    });
    print_table(rows, "rl");
    std::cout << '\n';
    return result;
}

using TextMatrix = std::vector<std::vector<std::string>>;

TextMatrix cost_matrix(const Graph &graph, const AllPairs &pairs) {
    TextMatrix rows{{""}};
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        rows[0].push_back(graph.name(vertex));
    for (int from = 0; from < graph.vertex_count(); from++) {
        rows.push_back({graph.name(from)});
        for (int to = 0; to < graph.vertex_count(); to++)
            rows.back().push_back(cost_text(pairs.cost(from, to)));
    }
    return rows;
}

void print_matrix(const Graph &graph, const TextMatrix &rows) {
    print_table(rows, "l" + std::string(graph.vertex_count(), 'r'));
}

// Floyd-Warshall: the matrix each time that the paths may go through one more vertex. A * marks what changed.
AllPairs floyd_warshall_in_steps(const Graph &graph) {
    TextMatrix before;
    return floyd_warshall(graph, [&](int middle, const AllPairs &pairs) {
        TextMatrix now = cost_matrix(graph, pairs);
        if (middle < 0) {
            std::cout << title("Only the edges") << '\n';
            print_matrix(graph, now);
        } else if (now == before) {
            std::cout << title("Also through " + graph.name(middle)) << ": nothing changes\n";
        } else {
            TextMatrix marked = now;
            for (std::size_t row = 1; row < now.size(); row++)
                for (std::size_t column = 1; column < now.size(); column++)
                    if (now[row][column] != before[row][column])
                        marked[row][column].insert(0, "*");
            std::cout << title("Also through " + graph.name(middle)) << '\n';
            print_matrix(graph, marked);
        }
        std::cout << '\n';
        before = now;
    });
}

Answer find_paths(const Graph &graph, int start, std::string algorithm, bool steps) {
    if (algorithm.empty()) {
        bool negative = std::any_of(graph.edges().begin(), graph.edges().end(),
                                    [](const Edge &e) { return e.weight < 0; });
        algorithm = negative ? "bellman-ford" : "dijkstra";
    }
    Answer answer;
    if (algorithm == "floyd-warshall") {
        answer.algorithm = "the Floyd-Warshall algorithm";
        AllPairs pairs = steps ? floyd_warshall_in_steps(graph) : floyd_warshall(graph);
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
            answer.costs.push_back(pairs.cost(start, vertex));
            answer.paths.push_back(pairs.path(graph, start, vertex));
        }
        return answer;
    }

    ShortestPaths result;
    if (algorithm == "dijkstra") {
        answer.algorithm = "Dijkstra's algorithm";
        result = steps ? dijkstra_in_steps(graph, start) : dijkstra(graph, start);
    } else if (algorithm == "bellman-ford") {
        answer.algorithm = "the Bellman-Ford algorithm";
        result = steps ? bellman_ford_in_steps(graph, start) : bellman_ford(graph, start);
    } else {
        throw UsageError("there is no path algorithm " + algorithm +
                         "; use dijkstra, bellman-ford or floyd-warshall");
    }
    answer.costs = result.costs;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        answer.paths.push_back(result.path_to(graph, vertex));
    answer.negative_cycle = result.negative_cycle;
    return answer;
}

void print_negative_cycle(const Graph &graph, const Path &cycle) {
    if (!cycle.empty())
        std::cout << warning("Negative cycle: ") << join(graph, cycle.vertices, " -> ") << ", "
                  << cycle.cost(graph) << " each time around\n";
}

int path_command(const Options &options) {
    check_command(options, 2, 3, "path <file> <from> [<to>]", {"--algorithm", "--steps"});
    const std::string &file = options.words[1];
    Graph graph = read_graph_file(file);
    int start = vertex_named(graph, options.words[2], file);
    int end = options.words.size() == 4 ? vertex_named(graph, options.words[3], file) : -1;
    Answer answer = find_paths(graph, start, options.algorithm, options.steps);

    if (end < 0) {
        std::cout << title("From " + graph.name(start)) << ", by " << answer.algorithm << "\n\n";
        std::vector<std::vector<std::string>> rows{{"to", "cost", "path"}};
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
            Weight cost = answer.costs[vertex];
            rows.push_back({graph.name(vertex), cost_text(cost),
                            cost == UNREACHABLE ? "no path"
                            : cost == UNBOUNDED ? "none is the shortest: one can go around a negative cycle"
                                                : join(graph, answer.paths[vertex].vertices, " -> ")});
        }
        print_table(rows, "lrl");
        if (!answer.negative_cycle.empty())
            std::cout << '\n';
        print_negative_cycle(graph, answer.negative_cycle);
        return ANSWER;
    }

    std::string ends = graph.name(start) + " to " + graph.name(end);
    if (answer.costs[end] == UNREACHABLE) {
        std::cout << warning("There is no path from " + ends + ".") << '\n';
        return NO_ANSWER;
    }
    if (answer.costs[end] == UNBOUNDED) {
        std::cout << warning("No path from " + ends + " is the shortest.")
                  << " It can go around a negative cycle, and costs less each time.\n";
        print_negative_cycle(graph, answer.negative_cycle);
        return NO_ANSWER;
    }
    const Path &path = answer.paths[end];
    std::cout << highlight(join(graph, path.vertices, " -> ")) << "\n\n";
    std::vector<std::vector<std::string>> rows{{"edge", "weight", "so far"}};
    Weight sum = 0;
    for (std::size_t i = 0; i < path.edges.size(); i++) {
        Weight weight = graph.edges()[path.edges[i]].weight;
        sum += weight;
        rows.push_back({graph.name(path.vertices[i]) + " -> " + graph.name(path.vertices[i + 1]),
                        std::to_string(weight), std::to_string(sum)});
    }
    if (!path.edges.empty()) {
        print_table(rows, "lrr");
        std::cout << '\n';
    }
    std::cout << "Cost " << answer.costs[end] << ", by " << answer.algorithm << ".\n";
    return ANSWER;
}

int matrix_command(const Options &options) {
    check_command(options, 1, 1, "matrix <file>", {"--steps", "--tsv"});
    if (options.steps && options.tsv)
        throw UsageError("--tsv is for other programs to read and --steps is not; use one of them");
    Graph graph = read_graph_file(options.words[1]);
    AllPairs pairs = options.steps ? floyd_warshall_in_steps(graph) : floyd_warshall(graph);
    if (options.tsv) {
        for (int from = 0; from < graph.vertex_count(); from++)
            for (int to = 0; to < graph.vertex_count(); to++)
                if (pairs.cost(from, to) != UNREACHABLE)
                    std::cout << graph.name(from) << '\t' << graph.name(to) << '\t'
                              << cost_text(pairs.cost(from, to)) << '\n';
        return ANSWER;
    }
    if (!options.steps)
        print_matrix(graph, cost_matrix(graph, pairs));
    if (pairs.has_negative_cycle()) {
        std::vector<int> on_one;
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
            if (pairs.cost(vertex, vertex) == UNBOUNDED)
                on_one.push_back(vertex);
        std::cout << (options.steps ? "" : "\n") << warning("The graph has a negative cycle.")
                  << " These vertices can go around one and come back: " << join(graph, on_one, ", ")
                  << ".\n";
    }
    return ANSWER;
}

void print_sort_steps(const Graph &graph, const std::vector<SortStep> &steps, bool by_kahn) {
    std::vector<std::vector<std::string>> rows;
    rows.push_back(
        {"step", by_kahn ? "taken" : "vertex", by_kahn ? "free to go next" : "path of the search"});
    if (!by_kahn)
        rows[0].insert(rows[0].begin() + 1, "");
    for (const SortStep &step : steps) {
        rows.push_back({std::to_string(rows.size()), graph.name(step.vertex),
                        join(graph, step.waiting, by_kahn ? ", " : " -> ")});
        if (!by_kahn)
            rows.back().insert(rows.back().begin() + 1,
                               step.kind == SortStep::Kind::enter ? "enter" : "leave");
    }
    print_table(rows, by_kahn ? "rll" : "rlll");
    std::cout << '\n';
}

int sort_command(const Options &options) {
    check_command(options, 1, 1, "sort <file>", {"--algorithm", "--steps"});
    if (!options.algorithm.empty() && options.algorithm != "kahn" && options.algorithm != "dfs")
        throw UsageError("there is no sort algorithm " + options.algorithm + "; use kahn or dfs");
    Graph graph = read_graph_file(options.words[1]);
    bool sorted = true, first = true;
    for (bool by_kahn : {true, false}) {
        if (!options.algorithm.empty() && by_kahn != (options.algorithm == "kahn"))
            continue;
        std::vector<SortStep> steps;
        SortObserver observer;
        if (options.steps)
            observer = [&](const SortStep &step) { steps.push_back(step); };
        TopologicalOrder result =
            by_kahn ? sort_by_kahn(graph, observer) : sort_by_depth_first_search(graph, observer);

        std::cout << (first ? "" : "\n") << title(by_kahn ? "Kahn's algorithm" : "Depth-first search")
                  << '\n';
        first = false;
        if (options.steps)
            print_sort_steps(graph, steps, by_kahn);
        if (result.cycle.empty()) {
            std::cout << highlight(join(graph, result.order, ", ")) << '\n';
        } else {
            std::cout << warning("No order: the graph has a cycle.") << ' '
                      << join(graph, result.cycle.vertices, " -> ") << '\n';
            sorted = false;
        }
    }
    return sorted ? ANSWER : NO_ANSWER;
}

int show_command(const Options &options) {
    check_command(options, 1, 1, "show <file>", {});
    Graph graph = read_graph_file(options.words[1]);
    std::cout << (graph.directed() ? "Directed" : "Undirected") << ", vertices: " << graph.vertex_count()
              << ", edges: " << graph.edge_count() << "\n\n";
    std::vector<std::vector<std::string>> rows{{"from", "to, with the weight of the edge"}};
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
        std::string arcs;
        for (const Arc &arc : graph.arcs_from(vertex))
            arcs += (arcs.empty() ? "" : ", ") + graph.name(arc.to) + " (" + std::to_string(arc.weight) + ")";
        rows.push_back({graph.name(vertex), arcs.empty() ? "nothing" : arcs});
    }
    print_table(rows, "ll");
    return ANSWER;
}

int convert_command(const Options &options) {
    check_command(options, 1, 1, "convert <file>", {});
    write_graph(std::cout, read_graph_file(options.words[1]));
    return ANSWER;
}

int times_command(const Options &options) {
    constexpr std::int64_t LARGEST = 2000;
    check_command(options, 0, 20, "times [<vertices> ...], with up to 20 sizes", {"--seed"});
    std::vector<int> sizes;
    for (std::size_t i = 1; i < options.words.size(); i++) {
        std::int64_t size;
        if (!parse_number(options.words[i], size) || size < 1 || size > LARGEST)
            throw UsageError("the number of vertices has to be from 1 to " + std::to_string(LARGEST) +
                             ", and not " + options.words[i]);
        sizes.push_back(static_cast<int>(size));
    }
    if (sizes.empty())
        sizes = {50, 100, 200, 400};
    return compare_times(sizes, static_cast<std::uint64_t>(options.seed)) ? ANSWER : NO_ANSWER;
}

int run(const Options &options) {
    std::string command = options.words.empty() ? "help" : options.words[0];
    if (command == "path")
        return path_command(options);
    if (command == "matrix")
        return matrix_command(options);
    if (command == "sort")
        return sort_command(options);
    if (command == "show")
        return show_command(options);
    if (command == "convert")
        return convert_command(options);
    if (command == "times")
        return times_command(options);
    if (command != "help")
        throw UsageError("there is no command " + command);
    std::cout << HELP;
    return ANSWER;
}

} // namespace

int main(int argc, char **argv) {
    try {
        Options options = parse_options({argv + 1, argv + argc});
        start_colours(options.no_color);
        return run(options);
    } catch (const UsageError &error) {
        std::cerr << "error: " << error.what() << "\nRun shortest_paths help to see the commands.\n";
    } catch (const GraphFileError &error) {
        std::cerr << "error: " << error.what() << '\n';
    } catch (const std::invalid_argument &error) { // the graph does not meet what the algorithm needs
        std::cerr << "error: " << error.what() << '\n';
    } catch (const std::bad_alloc &) {
        std::cerr << "error: there is not enough memory for a graph of this size\n";
    }
    return WRONG_USE;
}
