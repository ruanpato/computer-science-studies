// The command line: one command for each algorithm. It prints the steps, and with --dot it writes a drawing
// of each of them. Ends with 0, with 1 when there is no shortest path, and with 2 when the command, the file
// or the folder is wrong.
#include "console.h"
#include "graph_file.h"
#include "runs.h"
#include <algorithm>
#include <iostream>

namespace {

constexpr int ANSWER = 0, NO_ANSWER = 1, WRONG_USE = 2;

const char *HELP =
    "Draws what a graph algorithm does, step by step.\n"
    "\n"
    "  bfs <file> <start>         breadth-first search\n"
    "  dfs <file> <start>         depth-first search\n"
    "  prim <file> <start>        minimum spanning tree, by Prim's algorithm\n"
    "  kruskal <file>             minimum spanning tree, by Kruskal's algorithm\n"
    "  path <file> <from> <to>    shortest path\n"
    "  help                       this text\n"
    "\n"
    "  --dot <folder>             write each step to the folder as a DOT file, for Graphviz\n"
    "  --steps                    path: the steps of the algorithm too, and not only the path\n"
    "  --algorithm <name>         path: dijkstra or bellman-ford; without it, Dijkstra's when no weight is "
    "negative\n"
    "  --no-color                 no colours; they are also off with NO_COLOR and outside a terminal\n"
    "\n"
    "sh render.sh <folder> turns the DOT files into SVG images and into a page that goes through them.\n"
    "The files with the graphs are those of shortest-paths; its README has the format. In the folder "
    "graphs:\n"
    "  bfs graphs/night-museum.graph Door --dot build/museum\n";

class UsageError : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

struct Options {
    std::vector<std::string> words; // the command and what comes after it
    std::vector<std::string> used;  // the options of a command that were given
    std::string folder, algorithm;
    bool steps = false, no_color = false;
};

Options parse_options(const std::vector<std::string> &arguments) {
    Options options;
    for (std::size_t i = 0; i < arguments.size(); i++) {
        const std::string &word = arguments[i];
        auto value = [&] {
            if (i + 1 == arguments.size() || arguments[i + 1].empty() ||
                arguments[i + 1].compare(0, 2, "--") == 0)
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
        if (word == "--dot")
            options.folder = value();
        else if (word == "--steps")
            options.steps = true;
        else if (word == "--algorithm")
            options.algorithm = value();
        else
            throw UsageError("there is no option " + word);
    }
    return options;
}

// Stops when the command has too few or too many words, or an option of another command.
void check_command(const Options &options, std::size_t words, const std::string &usage,
                   const std::vector<std::string> &allowed) {
    if (options.words.size() - 1 != words)
        throw UsageError("the command is: graph_drawings " + usage);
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

void print_steps(const Sequence &sequence) {
    std::cout << title(sequence.title) << "\n\n";
    std::vector<std::vector<std::string>> rows{{"step", "what happens"}};
    for (const Drawing &step : sequence.steps)
        rows.push_back({std::to_string(rows.size()), step.caption});
    print_table(rows, "rl");
    std::cout << '\n';
}

void write_if_asked(const Options &options, const Graph &graph, const Sequence &sequence) {
    if (options.folder.empty())
        return;
    std::size_t frames = write_frames(options.folder, graph, sequence);
    std::cout << '\n'
              << highlight("Wrote " + std::to_string(frames) + (frames == 1 ? " drawing" : " drawings") +
                           " to " + options.folder)
              << ". To see them: sh render.sh " << options.folder << '\n';
}

int search_command(const Options &options) {
    const std::string &command = options.words[0];
    check_command(options, 2, command + " <file> <start>", {"--dot"});
    Graph graph = read_graph_file(options.words[1]);
    int start = vertex_named(graph, options.words[2], options.words[1]);
    Run<SearchTree> run =
        command == "bfs" ? draw_breadth_first(graph, start) : draw_depth_first(graph, start);
    print_steps(run.sequence);

    std::string order, tree;
    for (int vertex : run.result.order) {
        order += (order.empty() ? "" : ", ") + graph.name(vertex);
        int edge = run.result.previous_edge[vertex];
        if (edge >= 0)
            tree += (tree.empty() ? "" : ", ") + graph.name(graph.other_end(edge, vertex)) + " -> " +
                    graph.name(vertex);
    }
    std::cout << "Order: " << highlight(order) << "\nTree: " << highlight(tree.empty() ? "no edges" : tree)
              << '\n';
    write_if_asked(options, graph, run.sequence);
    return ANSWER;
}

int spanning_tree_command(const Options &options) {
    bool by_prim = options.words[0] == "prim";
    check_command(options, by_prim ? 2 : 1, by_prim ? "prim <file> <start>" : "kruskal <file>", {"--dot"});
    Graph graph = read_graph_file(options.words[1]);
    Run<SpanningTree> run = by_prim
                                ? draw_prim(graph, vertex_named(graph, options.words[2], options.words[1]))
                                : draw_kruskal(graph);
    print_steps(run.sequence);

    std::vector<std::vector<std::string>> rows{{"edge", "weight"}};
    for (int number : run.result.edges) {
        const Edge &edge = graph.edges()[number];
        rows.push_back({graph.name(edge.from) + " -- " + graph.name(edge.to), std::to_string(edge.weight)});
    }
    rows.push_back({"in all", std::to_string(run.result.cost)});
    print_table(rows, "lr");
    write_if_asked(options, graph, run.sequence);
    return ANSWER;
}

int path_command(const Options &options) {
    check_command(options, 3, "path <file> <from> <to>", {"--dot", "--steps", "--algorithm"});
    if (!options.algorithm.empty() && options.algorithm != "dijkstra" && options.algorithm != "bellman-ford")
        throw UsageError("there is no algorithm " + options.algorithm + "; use dijkstra or bellman-ford");
    Graph graph = read_graph_file(options.words[1]);
    int start = vertex_named(graph, options.words[2], options.words[1]);
    int end = vertex_named(graph, options.words[3], options.words[1]);
    bool negative = std::any_of(graph.edges().begin(), graph.edges().end(),
                                [](const Edge &edge) { return edge.weight < 0; });
    bool by_bellman_ford = options.algorithm.empty() ? negative : options.algorithm == "bellman-ford";
    Run<ShortestPaths> run = draw_path(graph, start, end, by_bellman_ford, options.steps);
    print_steps(run.sequence);

    Weight cost = run.result.costs[end];
    if (cost == UNREACHABLE) {
        std::cout << warning("There is no path.") << '\n';
    } else {
        bool unbounded = cost == UNBOUNDED;
        std::string text;
        for (int vertex :
             unbounded ? run.result.negative_cycle.vertices : run.result.path_to(graph, end).vertices)
            text += (text.empty() ? "" : " -> ") + graph.name(vertex);
        std::cout << (unbounded ? "Negative cycle: " : "Path: ")
                  << (unbounded ? warning(text) : highlight(text)) << '\n';
    }
    write_if_asked(options, graph, run.sequence);
    return is_cost(cost) ? ANSWER : NO_ANSWER;
}

int run(const Options &options) {
    std::string command = options.words.empty() ? "help" : options.words[0];
    if (command == "bfs" || command == "dfs")
        return search_command(options);
    if (command == "prim" || command == "kruskal")
        return spanning_tree_command(options);
    if (command == "path")
        return path_command(options);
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
        std::cerr << "error: " << error.what() << "\nRun graph_drawings help to see the commands.\n";
    } catch (
        const std::exception &error) { // the file, the folder, or a graph that the algorithm does not take
        std::cerr << "error: " << error.what() << '\n';
    }
    return WRONG_USE;
}
