// The command line of the work: reads a graph file, finds a maximum flow, a matching or a colouring and shows
// it, with the steps when they are asked for. `flow_and_colouring help` lists the commands.
#include "colouring.h"
#include "comparison.h"
#include "console.h"
#include "graph_file.h"
#include "matching.h"
#include "maximum_flow.h"
#include <algorithm>
#include <iostream>
#include <stdexcept>

namespace {

enum ExitCode { ANSWER = 0, NO_ANSWER = 1, WRONG_USE = 2 };

const char *const HELP = R"(Usage: flow_and_colouring <command> [<file> ...] [options]

  flow <file> <source> <sink>   the maximum flow, what each edge carries, and a minimum cut, by the
                                Edmonds-Karp algorithm. The weight of an edge is its capacity.
  match <file>                  the largest set of edges that share no vertex, in a bipartite graph, as a flow
  colour <file> [<vertex> ...]  a colour for each vertex, such that no edge joins two of the same colour. The
                                greedy algorithm colours the vertices named here first, in this order.
  compare [<vertices> ...]      how many colours each algorithm uses on random graphs; without sizes, with
                                10, 20, 50, 100 and 200 vertices
  help                          this text

Options
  --algorithm <name>   colour: greedy, dsatur or exact, which finds the fewest colours in a small graph. Without
                       it, greedy and dsatur.
  --order <name>       colour: the order of the greedy algorithm, for the vertices that the command does not
                       name: file, as in the file, or degree, from the most neighbours to the fewest. Without it,
                       file.
  --steps              flow and colour: also what the algorithm does at each step
  --tsv                flow and colour: lines for other programs to read, separated by tabs: <from> <to>
                       <capacity> <flow> for each edge, or <vertex> <colour>
  --seed <number>      compare: the seed of the random graphs, 125 without it
  --no-color           no colours in the terminal; the NO_COLOR variable does the same

It ends with 0 when there is an answer, with 1 when there is none (the graph of a matching is not bipartite)
and with 2 when the command, the file or the graph is wrong. The format of the files is in the README of
../shortest-paths.
)";

// What is wrong with the command line. main() adds how to get help.
class UsageError : public std::runtime_error {
  public:
    using std::runtime_error::runtime_error;
};

struct Options {
    std::vector<std::string> words; // the command and what follows it, without the options
    std::string algorithm;
    std::string order;
    bool steps = false;
    bool tsv = false;
    std::int64_t seed = 125;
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
        else if (word == "--order")
            options.order = value();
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
        throw UsageError("the command is: flow_and_colouring " + usage);
    for (const std::string &option : options.used)
        if (std::find(allowed.begin(), allowed.end(), option) == allowed.end())
            throw UsageError("the command " + options.words[0] + " does not take " + option);
    if (options.steps && options.tsv)
        throw UsageError("--tsv is for other programs to read and --steps is not; use one of them");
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

// The vertices that a test accepts, in the order of the graph.
template <typename Test> std::string list_vertices(const Graph &graph, Test test) {
    std::string text;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        if (test(vertex))
            text += (text.empty() ? "" : ", ") + graph.name(vertex);
    return text.empty() ? "nothing" : text;
}

std::string count(int number, const std::string &one, const std::string &many) {
    return std::to_string(number) + ' ' + (number == 1 ? one : many);
}

// A path, with <- where it goes against a directed edge.
std::string path_text(const Graph &graph, const Augmentation &step) {
    std::string text = graph.name(step.path.vertices[0]);
    for (std::size_t i = 0; i < step.path.edges.size(); i++)
        text += (step.against[i] ? " <- " : " -> ") + graph.name(step.path.vertices[i + 1]);
    return text;
}

// The flow, with a row for each path that the algorithm fills.
MaximumFlow flow_in_steps(const Graph &graph, int source, int sink) {
    std::vector<std::vector<std::string>> rows{{"step", "path", "sends", "in all"}};
    bool against = false;
    MaximumFlow result = edmonds_karp(graph, source, sink, [&](const Augmentation &step) {
        rows.push_back({std::to_string(rows.size()), path_text(graph, step), std::to_string(step.amount),
                        std::to_string(step.value)});
        against = against || std::find(step.against.begin(), step.against.end(), true) != step.against.end();
    });
    print_table(rows, "rlrr");
    if (against)
        std::cout << faint("\n<- goes against an edge, and takes back what it carried.") << '\n';
    std::cout << '\n';
    return result;
}

int flow_command(const Options &options) {
    check_command(options, 3, 3, "flow <file> <source> <sink>", {"--steps", "--tsv"});
    const std::string &file = options.words[1];
    Graph graph = read_graph_file(file);
    int source = vertex_named(graph, options.words[2], file),
        sink = vertex_named(graph, options.words[3], file);
    MaximumFlow result =
        options.steps ? flow_in_steps(graph, source, sink) : edmonds_karp(graph, source, sink);

    if (options.tsv) {
        for (int number = 0; number < graph.edge_count(); number++) {
            const Edge &edge = graph.edges()[number];
            std::cout << graph.name(edge.from) << '\t' << graph.name(edge.to) << '\t' << edge.weight << '\t'
                      << result.flow[number] << '\n';
        }
        return ANSWER;
    }

    std::cout << title("The flow from " + graph.name(source) + " to " + graph.name(sink) + " is " +
                       std::to_string(result.value))
              << ", with " << count(result.augmentations, "path", "paths") << ".\n\n";
    std::vector<std::vector<std::string>> rows{{"edge", "carries", "of", ""}};
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        Weight carried = result.flow[number];
        // An undirected edge is shown in the direction in which it carries something.
        int from = carried < 0 ? edge.to : edge.from, to = carried < 0 ? edge.from : edge.to;
        bool in_cut = std::binary_search(result.cut.begin(), result.cut.end(), number);
        rows.push_back(
            {graph.name(from) + (graph.directed() || carried != 0 ? " -> " : " -- ") + graph.name(to),
             std::to_string(carried < 0 ? -carried : carried), std::to_string(edge.weight),
             in_cut ? "cut" : ""});
    }
    print_table(rows, "lrrl");

    Weight cut = 0;
    for (int edge : result.cut)
        cut += graph.edges()[edge].weight;
    std::cout << '\n'
              << title("A minimum cut") << " has "
              << count(static_cast<int>(result.cut.size()), "edge", "edges") << " and capacity " << cut
              << ", the same as the flow.\n"
              << "  the side of " << graph.name(source) << ": "
              << list_vertices(graph, [&](int vertex) { return result.source_side[vertex]; })
              << "\n  the side of " << graph.name(sink) << ": "
              << list_vertices(graph, [&](int vertex) { return !result.source_side[vertex]; }) << '\n';
    return ANSWER;
}

int match_command(const Options &options) {
    check_command(options, 1, 1, "match <file>", {});
    Graph graph = read_graph_file(options.words[1]);
    TwoSides sides = two_sides(graph);
    if (!sides.odd_cycle.empty()) {
        std::string cycle;
        for (int vertex : sides.odd_cycle.vertices)
            cycle += (cycle.empty() ? "" : " -- ") + graph.name(vertex);
        std::cout << warning("The graph is not bipartite.") << " It has a cycle with an odd number of edges, "
                  << sides.odd_cycle.edges.size() << ": " << cycle << '\n';
        return NO_ANSWER;
    }

    if (graph.edge_count() == 0) {
        std::cout << "The graph has no edges, so there is nobody to pair.\n";
        return ANSWER;
    }
    Matching matching = largest_matching(graph, sides.left);
    std::vector<bool> matched(graph.vertex_count(), false);
    std::cout << title(count(static_cast<int>(matching.edges.size()), "pair", "pairs")) << "\n";
    for (int number : matching.edges) {
        const Edge &edge = graph.edges()[number];
        bool forwards = sides.left[edge.from];
        matched[edge.from] = matched[edge.to] = true;
        std::cout << "  " << highlight(graph.name(forwards ? edge.from : edge.to)) << " -- "
                  << highlight(graph.name(forwards ? edge.to : edge.from)) << '\n';
    }
    std::cout << "\nWithout a pair: " << list_vertices(graph, [&](int vertex) { return !matched[vertex]; })
              << "\n"
              << "No more are possible: every edge has an end among "
              << list_vertices(graph,
                               [&](int vertex) {
                                   return std::find(matching.cover.begin(), matching.cover.end(), vertex) !=
                                          matching.cover.end();
                               })
              << ",\nand each of these can be in one pair only.\n";
    return ANSWER;
}

void print_colouring(const Graph &graph, const Colouring &result) {
    std::vector<std::vector<std::string>> rows{{"colour", "vertices"}};
    for (int colour = 0; colour < result.colours; colour++)
        rows.push_back({std::to_string(colour + 1),
                        list_vertices(graph, [&](int vertex) { return result.colour[vertex] == colour; })});
    print_table(rows, "rl");
}

int colour_command(const Options &options) {
    constexpr std::size_t ANY_NUMBER = 1000000;
    check_command(options, 1, ANY_NUMBER, "colour <file> [<vertex> ...]",
                  {"--algorithm", "--order", "--steps", "--tsv"});
    const std::string &file = options.words[1], &algorithm = options.algorithm;
    if (!algorithm.empty() && algorithm != "greedy" && algorithm != "dsatur" && algorithm != "exact")
        throw UsageError("there is no colouring algorithm " + algorithm + "; use greedy, dsatur or exact");
    if (!options.order.empty() && options.order != "file" && options.order != "degree")
        throw UsageError("there is no order " + options.order + "; use file or degree");
    if (options.tsv && algorithm.empty())
        throw UsageError("--tsv needs one algorithm: add --algorithm greedy, dsatur or exact");
    bool ordered = options.words.size() > 2 || !options.order.empty();
    if (ordered && !algorithm.empty() && algorithm != "greedy")
        throw UsageError("only the greedy algorithm takes an order; " + algorithm + " chooses its own");
    if (options.steps && algorithm == "exact")
        throw UsageError(
            "exact has no --steps, as it goes back and forth too many times; use greedy or dsatur");

    Graph graph = read_graph_file(file);
    std::vector<int> order;
    std::string order_text =
        options.order == "degree" ? "the most neighbours first" : "in the order of the file";
    for (std::size_t word = 2; word < options.words.size(); word++) {
        int vertex = vertex_named(graph, options.words[word], file);
        if (std::find(order.begin(), order.end(), vertex) != order.end())
            throw UsageError("the vertex " + graph.name(vertex) + " is in the order twice");
        order.push_back(vertex);
        order_text = "in the order of the command";
    }
    std::size_t named = order.size();
    for (int vertex : options.order == "degree" ? degree_order(graph) : graph_order(graph))
        if (std::find(order.begin(), order.begin() + named, vertex) == order.begin() + named)
            order.push_back(vertex);

    bool first = true;
    for (const std::string name : {"greedy", "dsatur", "exact"}) {
        if (algorithm.empty() ? name == "exact" : name != algorithm)
            continue;
        std::vector<std::vector<std::string>> steps{
            {"step", "vertex", "colours around it", "neighbours without one", "gets"}};
        ColouringObserver observer;
        if (options.steps)
            observer = [&](const ColouringStep &step) {
                steps.push_back({std::to_string(steps.size()), graph.name(step.vertex),
                                 std::to_string(step.saturation), std::to_string(step.uncoloured),
                                 std::to_string(step.colours[step.vertex] + 1)});
            };
        Colouring result = name == "greedy"   ? greedy_colouring(graph, order, observer)
                           : name == "dsatur" ? dsatur(graph, observer)
                                              : fewest_colours(graph);
        if (options.tsv) {
            for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
                std::cout << graph.name(vertex) << '\t' << result.colour[vertex] + 1 << '\n';
            continue;
        }
        std::cout << (first ? "" : "\n")
                  << title(name == "greedy"   ? "Greedy, " + order_text
                           : name == "dsatur" ? "DSATUR"
                                              : "The fewest possible")
                  << ": " << highlight(count(result.colours, "colour", "colours")) << "\n\n";
        first = false;
        if (options.steps) {
            print_table(steps, "rlrrr");
            std::cout << '\n';
        }
        print_colouring(graph, result);
    }
    return ANSWER;
}

int compare_command(const Options &options) {
    constexpr std::int64_t LARGEST = 500;
    check_command(options, 0, 20, "compare [<vertices> ...], with up to 20 sizes", {"--seed"});
    std::vector<int> sizes;
    for (std::size_t i = 1; i < options.words.size(); i++) {
        std::int64_t size;
        if (!parse_number(options.words[i], size) || size < 1 || size > LARGEST)
            throw UsageError("the number of vertices has to be from 1 to " + std::to_string(LARGEST) +
                             ", and not " + options.words[i]);
        sizes.push_back(static_cast<int>(size));
    }
    if (sizes.empty())
        sizes = {10, 20, 50, 100, 200};
    return compare_colourings(sizes, static_cast<std::uint64_t>(options.seed)) ? ANSWER : NO_ANSWER;
}

int run(const Options &options) {
    std::string command = options.words.empty() ? "help" : options.words[0];
    if (command == "flow")
        return flow_command(options);
    if (command == "match")
        return match_command(options);
    if (command == "colour")
        return colour_command(options);
    if (command == "compare")
        return compare_command(options);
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
        std::cerr << "error: " << error.what() << "\nRun flow_and_colouring help to see the commands.\n";
    } catch (const GraphFileError &error) {
        std::cerr << "error: " << error.what() << '\n';
    } catch (const std::invalid_argument &error) { // the graph does not meet what the algorithm needs
        std::cerr << "error: " << error.what() << '\n';
    } catch (const std::bad_alloc &) {
        std::cerr << "error: there is not enough memory for a graph of this size\n";
    }
    return WRONG_USE;
}
