// The command line, from end to end. The tests run in the folder of the work and write to build/.
#include "check.hpp"
#include "cli.hpp"
#include "draw.hpp"
#include "instance.hpp"
#include "search.hpp"
#include "support.hpp"
#include "text.hpp"

#include <algorithm>
#include <fstream>
#include <iterator>
#include <sstream>

namespace {

struct Output {
    int status;
    std::string text;
};

Output tsp(const std::string &command, bool colour = false, bool animated = false) {
    std::istringstream words(command);
    const std::vector<std::string> arguments{std::istream_iterator<std::string>(words), {}};
    std::ostringstream out;
    const int status = run_command(arguments, {out, out, colour, animated});
    return {status, out.str()};
}

std::string content(const std::string &file) {
    std::ifstream in(file, std::ios::binary);
    return std::string(std::istreambuf_iterator<char>(in), {});
}

void write(const std::string &file, const std::string &text) {
    std::ofstream(file, std::ios::binary) << text;
}

std::size_t lines(const std::string &text) {
    return std::count(text.begin(), text.end(), '\n');
}

} // namespace

TEST("colours are on when they are wanted, and --no-color turns them off") {
    const std::string command = "solve examples/cafes.tsp --budget 500";
    CHECK(contains(tsp(command, true).text, "\x1b["));
    CHECK(tsp(command + " --no-color", true).text == tsp(command).text);
}

TEST("the tour, the log and the drawing that solve writes can be read again and agree with what it prints") {
    const Output solved =
        tsp("solve examples/chessboard.tsp --with tabu --seed 4 --budget 3000 --tour build/t.tour --log "
            "build/t.csv --svg build/t.svg");
    CHECK(solved.status == exit_ok) << solved.text;
    const Instance chessboard = parse_instance(content("examples/chessboard.tsp"));
    const std::int64_t length = check_tour(chessboard, parse_tour(content("build/t.tour")));
    CHECK(contains(solved.text, thousands(length))) << length << solved.text;
    CHECK(contains(tsp("check examples/chessboard.tsp build/t.tour").text,
                   "its length is " + thousands(length)));
    const std::string log = content("build/t.csv");
    CHECK(log.rfind("reads,cost_computations,cost\n", 0) == 0);
    CHECK(contains(log.substr(log.size() - 12), "," + std::to_string(length) + "\n")) << log;
    const std::string svg = content("build/t.svg");
    CHECK(svg.rfind("<svg ", 0) == 0 && contains(svg, "</svg>\n") &&
          contains(svg, "chessboard, tabu with seed 4"));
    std::size_t circles = 0;
    for (std::size_t i = svg.find("<circle"); i != std::string::npos; i = svg.find("<circle", i + 1))
        circles++;
    CHECK(circles == 64) << circles;
}

TEST("compare writes one line per run and one per part of each curve, and the same numbers for any number of "
     "threads") {
    const std::string command =
        "compare examples/cafes.tsp examples/chessboard.tsp --runs 3 --budget 400 --csv build/c.csv "
        "--curves build/k.csv --parts 4";
    const Output one = tsp(command + " --threads 1");
    CHECK(one.status == exit_ok) << one.text;
    const std::string runs = content("build/c.csv"), curves = content("build/k.csv");
    const std::size_t count = 2 * techniques().size() * 3;
    CHECK(lines(runs) == 1 + count && lines(curves) == 1 + 4 * count) << lines(runs) << lines(curves);
    CHECK(contains(runs, "cafes,13,random,1,400,5200,400,")) << runs;
    CHECK(contains(runs, ",6400,by construction\n") && contains(runs, ",3482,exact\n"));
    CHECK(contains(curves, "chessboard,memetic,3,0.25,"));
    const Output many = tsp(command + " --threads 5");
    CHECK(many.text == one.text && content("build/c.csv") == runs && content("build/k.csv") == curves);
}

TEST("tune tries every combination of the values") {
    const Output tuned =
        tsp("tune examples/cafes.tsp --with ants --runs 2 --budget 300 --set ants=2,5 --set rho=0.1,0.2,0.5");
    CHECK(tuned.status == exit_ok && lines(tuned.text) == 2 + 1 + 2 + 6) << tuned.text;
}

TEST("while a search is watched, each frame is drawn over the one before in a terminal, and comes after it "
     "elsewhere") {
    const std::string command = "solve examples/chessboard.tsp --with local --budget 500 --watch";
    const Output terminal = tsp(command, false, true), file = tsp(command);
    CHECK(contains(terminal.text, "A\x1b[J") && contains(terminal.text, "% of the budget"));
    CHECK(!contains(file.text, "\x1b") && contains(file.text, "% of the budget"));
}

TEST("a map has the width that was asked for at most, and an instance without coordinates has none") {
    const Instance instance = random_points(30, 1);
    const Tour tour = Random(1).permutation(30);
    for (const int width : {1, 2, 20, 72}) {
        std::istringstream map(draw_map(instance, tour, width));
        std::string line;
        std::size_t widest = 0;
        while (std::getline(map, line))
            widest = std::max(widest, columns(line));
        CHECK(widest <= static_cast<std::size_t>(width) && widest > 0) << width << widest;
    }
    const Instance matrix = random_matrix(5, 1);
    CHECK(draw_map(matrix, {0, 1, 2, 3, 4}).empty());
    CHECK(contains(message_of([&] { draw_svg(matrix, {0, 1, 2, 3, 4}, ""); }), "no coordinates"));
    CHECK(!draw_map(Instance(parse_instance("DIMENSION : 3\nEDGE_WEIGHT_TYPE : EUC_2D\nNODE_COORD_SECTION\n"
                                            "1 5 5\n2 5 5\n3 5 5\n")),
                    {0, 1, 2})
               .empty())
        << "three cities in one place";
}

TEST("every example is what its comment says: the command that made it makes the same cities") {
    for (const std::string name : {"cafes", "chessboard", "carousel", "lakes"}) {
        const Instance instance = parse_instance(content("examples/" + name + ".tsp"));
        const std::string &comment = instance.comment;
        CHECK(instance.name == name && comment.rfind("tsp ", 0) == 0) << name << comment;
        const Output again = tsp(comment.substr(4, comment.find('.') - 4));
        const Instance other = parse_instance(again.text);
        for (int a = 0; a < instance.cities(); a++) {
            for (int b = 0; b < instance.cities(); b++)
                CHECK(instance.distance(a, b) == other.distance(a, b)) << name << a << b;
        }
    }
}

TEST("mistakes on the command line and in files say what to do next and exit with status 2") {
    write("build/bad.tsp", "NAME : bad\nTYPE : TSP\nDIMENSION : many\n");
    write("build/short.tour", "TOUR_SECTION\n1 2 3 -1\n-1\n");
    write("build/false.tsp", "NAME : x\nCOMMENT : The shortest tour has length 1000.\nDIMENSION : 4\n"
                             "EDGE_WEIGHT_TYPE : EUC_2D\nNODE_COORD_SECTION\n1 0 0\n2 0 1\n3 1 1\n4 1 0\n");
    const struct {
        std::string command, message;
    } cases[] = {
        {"", "Usage: tsp"},
        {"sole examples/lakes.tsp", "unknown command \"sole\"; tsp help lists the commands"},
        {"solve", "this command needs more arguments, as in: tsp solve examples/lakes.tsp"},
        {"solve a.tsp b.tsp", "this command needs fewer arguments"},
        {"solve missing.tsp", "cannot read missing.tsp"},
        {"solve build/bad.tsp",
         "build/bad.tsp:3: error: DIMENSION is a whole number from 3 to 5000\n  DIMENSION : many\n"},
        {"solve examples/lakes.tsp --with magic", "there is no technique \"magic\""},
        {"solve examples/lakes.tsp --budget 0", "--budget takes a whole number from 1"},
        {"solve examples/lakes.tsp --budget", "--budget needs a value"},
        {"solve examples/lakes.tsp --budget 3", "200 cost computations are enough for it"},
        {"solve examples/lakes.tsp --seed x", "not \"x\""},
        {"solve examples/lakes.tsp --loud", "unknown option --loud"},
        {"solve examples/lakes.tsp --set hot", "--set takes NAME=VALUE"},
        {"solve examples/lakes.tsp --set hot=very", "the value of hot is a number, not \"very\""},
        {"solve examples/lakes.tsp --budget 300 --tour nowhere/x.tour", "cannot write nowhere/x.tour"},
        {"solve build/false.tsp --budget 50", "the tour is shorter than the shortest one"},
        {"compare build/false.tsp --budget 50", "a tour is shorter than the shortest one"},
        {"compare examples/lakes.tsp --set hot=1", "--set needs one technique here"},
        {"tune examples/lakes.tsp --set hot=1", "tune needs one technique"},
        {"tune examples/lakes.tsp --with ants", "tune needs the values of one or two parameters"},
        {"exact examples/lakes.tsp", "up to 18 cities, and this instance has 100"},
        {"check examples/lakes.tsp build/short.tour", "the tour has 3 cities, and the instance 100"},
        {"generate grid 9", "a grid has an even number of cities"},
        {"generate uniform 1", "takes a whole number from 4 to 5000"},
    };
    for (const auto &c : cases) {
        const Output output = tsp(c.command);
        CHECK(output.status == exit_error && contains(output.text, c.message))
            << c.command << output.status << output.text;
    }
    CHECK(tsp("help").status == exit_ok && contains(tsp("help").text, "Usage: tsp"));
}
