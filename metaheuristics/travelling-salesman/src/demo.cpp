// The scripted tour of the commands. It reads examples/ and writes to build/, so it runs in the folder of the
// work.
#include "cli.hpp"
#include "text.hpp"

#include <ostream>
#include <sstream>

namespace {

struct Step {
    std::string title;
    std::string explanation;
    std::string command;             // the arguments of tsp, with blanks between them
    std::vector<std::string> expect; // text that the output must contain, whatever its blanks
    std::size_t lines = 0;           // show only the first lines; 0 shows all
};

const std::vector<Step> &steps() {
    static const std::vector<Step> all = {
        {"A map of cafés",
         "Thirteen cafés, and a coffee van that has to visit each one and go home. There are 239,500,800 "
         "tours.",
         "info examples/cafes.tsp",
         {"cities 13", "EUC_2D", "about 10^8"}},
        {"Small enough to be sure",
         "The exact solution keeps the shortest path for each set of cities and each last one. One city more "
         "takes a "
         "little more than twice as long, so it ends at 18 cities, and everything else here is a search "
         "without a "
         "promise.",
         "exact examples/cafes.tsp --map",
         {"the shortest tour of cafes has length 3,482"}},
        {"Always on to the nearest one",
         "A chessboard of 64 squares, 100 apart: no tour is shorter than 6,400. The greedy one walks well "
         "until it has to "
         "come back for the squares that it passed by.",
         "solve examples/chessboard.tsp --with nearest --map",
         {"shortest 6,400 (by construction)", "18.12% longer", "64 candidates"}},
        {"Down until nothing helps",
         "Take out two roads, put in two others, and keep the change if the tour is shorter. When no "
         "exchange helps, start "
         "again from another tour. The line is the best length over the budget.",
         "solve examples/chessboard.tsp --with local",
         {"monotone local search", "shortest 6,400 (by construction)"}},
        {"Worse steps, on purpose",
         "A hundred fishing spots around five lakes. Simulated annealing accepts longer tours, often at "
         "first and almost "
         "never at the end, and so gets out of where the local search is stuck.",
         "solve examples/lakes.tsp --with annealing --map",
         {"lakes, 100 cities", "20,000 of 20,000 cost computations"}},
        {"Every technique, the same seeds, the same budget",
         "A cost computation is the sum of one tour, n distances. Whatever a technique looks at is counted "
         "in the same "
         "unit, so trying an exchange costs 4/n of one.",
         "compare examples/chessboard.tsp examples/lakes.tsp --runs 10 --budget 10000",
         {"chessboard, 64 cities, 10 runs of 10,000 cost computations", "random", "nearest", "local", "tabu",
          "annealing", "ants", "evolution", "memetic"}},
        {"The knobs",
         "Each technique has parameters, and a value is good or bad for a budget and a kind of instance. Too "
         "cold from the "
         "start, annealing is a local search with extra work.",
         "tune examples/lakes.tsp --with annealing --runs 10 --set hot=0.05,0.2,1,5 --set cold=0.005,0.05",
         {"simulated annealing with 2-opt, 10 runs", "hot cold best median gap", "0.05 0.005"}},
        {"Keep what was found",
         "The tour goes to a file in the TSPLIB format, every improvement to a CSV file, and the map to an "
         "SVG drawing.",
         "solve examples/lakes.tsp --with memetic --tour build/lakes.tour --log build/lakes.csv --svg "
         "build/lakes.svg",
         {"wrote build/lakes.tour", "wrote build/lakes.csv", "wrote build/lakes.svg"}},
        {"And check it",
         "The check reads the tour from the file and adds the roads again. The lower bound says how good it "
         "is, without "
         "knowing the shortest tour.",
         "check examples/lakes.tsp build/lakes.tour",
         {"✔ the tour visits each of the 100 cities once"}},
        {"An instance from a seed",
         "The same seed gives the same cities. For the kinds circle and grid, the shortest tour is known by "
         "construction.",
         "generate grid 64 --seed 1",
         {"COMMENT : tsp generate grid 64 --seed 1. The shortest tour has length 6400.",
          "EDGE_WEIGHT_TYPE : EUC_2D"},
         8},
        {"What each one takes",
         "Every technique has the same interface: an instance, a seed, a budget and settings in, and the "
         "best tour with "
         "its log out.",
         "techniques",
         {"random random search", "ants ant colony optimisation", "memetic"},
         12},
    };
    return all;
}

// One blank for each run of blanks, so that what a step expects does not depend on the width of a column.
std::string squeeze(const std::string &text) {
    std::string out, word;
    std::istringstream in(text);
    while (in >> word)
        out += (out.empty() ? "" : " ") + word;
    return out;
}

std::string without_colours(const std::string &text) {
    std::string out;
    for (std::size_t i = 0; i < text.size(); i++) {
        if (text[i] == '\x1b') {
            while (i < text.size() && text[i] != 'm')
                i++;
        } else {
            out += text[i];
        }
    }
    return out;
}

std::string wrap(const std::string &text, std::size_t width) {
    std::string out, line, word;
    std::istringstream in(text);
    while (in >> word) {
        if (!line.empty() && columns(line) + columns(word) + 1 > width) {
            out += "   " + line + "\n";
            line.clear();
        }
        line += (line.empty() ? "" : " ") + word;
    }
    return out + "   " + line;
}

std::string clip(const std::string &text, std::size_t lines) {
    std::string out, line;
    std::istringstream in(text);
    std::size_t count = 0;
    while (std::getline(in, line)) {
        if (lines == 0 || count < lines)
            out += line + "\n";
        count++;
    }
    if (lines > 0 && count > lines)
        out += "   … " + std::to_string(count - lines) + " more lines\n";
    return out;
}

} // namespace

int run_demo(const Terminal &terminal) {
    const Paint paint(terminal.colour);
    const std::size_t count = steps().size();
    for (std::size_t i = 0; i < count; i++) {
        const Step &step = steps()[i];
        terminal.out << paint.cyan("━━ " + std::to_string(i + 1) + "/" + std::to_string(count)) << " "
                     << paint.bold(step.title) << "\n";
        terminal.out << paint.dim(wrap(step.explanation, 100)) << "\n";
        terminal.out << paint.yellow("$") << " tsp " << step.command << "\n";
        std::vector<std::string> arguments;
        std::istringstream words(step.command);
        for (std::string word; words >> word;)
            arguments.push_back(word);
        std::ostringstream output;
        const int status = run_command(arguments, {output, output, terminal.colour, false});
        terminal.out << clip(output.str(), step.lines);
        const std::string plain = squeeze(without_colours(output.str()));
        std::string missing;
        for (const std::string &text : step.expect) {
            if (plain.find(squeeze(text)) == std::string::npos)
                missing += " \"" + text + "\"";
        }
        if (status != exit_ok || !missing.empty()) {
            terminal.out << paint.red("✘") << " step " << i + 1 << " exited with " << status
                         << (missing.empty() ? "" : " and did not print" + missing) << "\n";
            return exit_error;
        }
        terminal.out << "\n";
    }
    terminal.out << paint.green("✔") << " all " << count << " steps showed what they describe.\n";
    return exit_ok;
}
