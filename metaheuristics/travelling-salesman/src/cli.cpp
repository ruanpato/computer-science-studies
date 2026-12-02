#include "cli.hpp"

#include "draw.hpp"
#include "experiment.hpp"
#include "reference.hpp"
#include "search.hpp"
#include "text.hpp"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>

namespace {

const char *const usage = R"(tsp, search heuristics for the travelling salesman problem

Usage: tsp <command> [options] FILE...

FILE is an instance in the TSPLIB format, such as examples/lakes.tsp. A city is a number from 1 up.

Search
  solve FILE               the best tour that a technique finds
    --with TECHNIQUE       random, nearest, local, tabu, annealing (the default), ants, evolution or memetic
    --seed N               the same seed gives the same tour (1)
    --budget N             in cost computations (20000)
    --set NAME=VALUE       a parameter of the technique; tsp techniques lists them
    --map                  the tour, drawn in the terminal
    --watch                the map again at each better tour, while the search runs
    --tour, --log, --svg FILE   write the tour, every improvement as CSV, or a drawing
  techniques               the techniques, their parameters and what they do

Compare
  compare FILE...          every technique many times, with the same seeds and the same budget
    --with A,B             only these techniques
    --runs N               runs of each one (20)
    --csv, --curves FILE   write every run, or its best length after each part of the budget, as CSV
    --parts N              how many parts the curves have (50)
  tune FILE --with TECHNIQUE --set NAME=V1,V2...
                           the same for each combination of values of one or two parameters
  --threads N              how many runs at the same time (one per processor); the results do not depend on it

Know
  info FILE                the cities, the distances and the shortest tour, if it is known
  exact FILE               the shortest tour, for 18 cities at most (--map, --tour, --svg)
  bound FILE               a length that no tour can beat
  check FILE TOUR          the length of a tour in a file, or what is wrong with it
  generate KIND CITIES     an instance: uniform, clusters, circle or grid (--seed N)

  demo                     a scripted tour of the commands, without input
  help                     this text

Options
  --no-color               no colours (the NO_COLOR variable does the same)

Mistakes in the command line or in a file exit with status 2.
)";

struct Options {
    std::vector<std::string> arguments;
    std::vector<std::pair<std::string, std::string>> settings;
    std::string technique, tour_file, log_file, svg_file, csv_file, curves_file;
    std::int64_t budget = 20000;
    std::uint64_t seed = 1;
    int runs = 20, threads = 0, parts = 50;
    bool map = false, watch = false, colour = true;
};

std::int64_t whole(const std::string &option, const std::string &text, std::int64_t least,
                   std::int64_t most) {
    std::size_t used = 0;
    std::int64_t value = 0;
    try {
        value = std::stoll(text, &used);
    } catch (const std::exception &) {
    }
    if (used == 0 || used != text.size() || value < least || value > most)
        throw std::invalid_argument(option + " takes a whole number from " + std::to_string(least) + " to " +
                                    std::to_string(most) + ", not \"" + text + "\"");
    return value;
}

double real(const std::string &name, const std::string &text) {
    std::size_t used = 0;
    double value = 0;
    try {
        value = std::stod(text, &used);
    } catch (const std::exception &) {
    }
    if (used == 0 || used != text.size())
        throw std::invalid_argument("the value of " + name + " is a number, not \"" + text + "\"");
    return value;
}

Options parse_options(const std::vector<std::string> &arguments) {
    Options o;
    for (std::size_t i = 1; i < arguments.size(); i++) {
        const std::string &a = arguments[i];
        const auto value = [&]() -> const std::string & {
            if (i + 1 == arguments.size())
                throw std::invalid_argument(a + " needs a value");
            return arguments[++i];
        };
        if (a == "--with") {
            o.technique = value();
        } else if (a == "--seed") {
            o.seed = whole(a, value(), 0, INT64_MAX / 2);
        } else if (a == "--budget") {
            o.budget = whole(a, value(), 1, 1000000000000);
        } else if (a == "--runs") {
            o.runs = static_cast<int>(whole(a, value(), 1, 100000));
        } else if (a == "--threads") {
            o.threads = static_cast<int>(whole(a, value(), 1, 1024));
        } else if (a == "--parts") {
            o.parts = static_cast<int>(whole(a, value(), 1, 10000));
        } else if (a == "--set") {
            const std::string &text = value();
            const auto equal = text.find('=');
            if (equal == std::string::npos || equal == 0)
                throw std::invalid_argument("--set takes NAME=VALUE, not \"" + text + "\"");
            o.settings.push_back({text.substr(0, equal), text.substr(equal + 1)});
        } else if (a == "--tour") {
            o.tour_file = value();
        } else if (a == "--log") {
            o.log_file = value();
        } else if (a == "--svg") {
            o.svg_file = value();
        } else if (a == "--csv") {
            o.csv_file = value();
        } else if (a == "--curves") {
            o.curves_file = value();
        } else if (a == "--map") {
            o.map = true;
        } else if (a == "--watch") {
            o.watch = true;
        } else if (a == "--no-color") {
            o.colour = false;
        } else if (a.compare(0, 2, "--") == 0) {
            throw std::invalid_argument("unknown option " + a + "; tsp help lists the options");
        } else {
            o.arguments.push_back(a);
        }
    }
    return o;
}

std::vector<std::string> split(const std::string &text) {
    std::vector<std::string> out;
    std::istringstream in(text);
    std::string part;
    while (std::getline(in, part, ','))
        out.push_back(part);
    return out;
}

// A mistake inside a file that was read, with its place.
struct FileError {
    std::string file, message, text;
    int line;
};

std::string read_file(const std::string &name) {
    std::ifstream in(name, std::ios::binary);
    if (!in)
        throw std::invalid_argument("cannot read " + name);
    return std::string(std::istreambuf_iterator<char>(in), {});
}

void write_file(const std::string &name, const std::string &text) {
    std::ofstream out(name, std::ios::binary);
    out << text;
    out.close();
    if (!out)
        throw std::invalid_argument("cannot write " + name);
}

template <typename Parse> auto read(const std::string &name, Parse parse) {
    const std::string text = read_file(name);
    try {
        return parse(text);
    } catch (const ParseError &error) {
        std::istringstream lines(text);
        std::string line;
        for (int i = 0; i < error.line; i++)
            std::getline(lines, line);
        line.erase(line.find_last_not_of('\r') + 1);
        throw FileError{name, error.what(), line, error.line};
    }
}

Instance read_instance(const std::string &name) {
    Instance instance = read(name, parse_instance);
    if (instance.name.empty())
        instance.name = name.substr(name.find_last_of("/\\") + 1);
    return instance;
}

std::string count(std::int64_t n, const std::string &one, const std::string &many) {
    return thousands(n) + " " + (n == 1 ? one : many);
}

class Command {
  public:
    Command(const Options &options, const Terminal &terminal)
        : o_(options), t_(terminal), p_(terminal.colour && options.colour) {}

    int run(const std::string &name);

  private:
    const Options &o_;
    const Terminal &t_;
    const Paint p_;

    void need(std::size_t least, std::size_t most, const std::string &example) const {
        const std::size_t n = o_.arguments.size();
        if (n < least || n > most)
            throw std::invalid_argument(std::string("this command needs ") + (n < least ? "more" : "fewer") +
                                        " arguments, as in: tsp " + example);
    }
    std::vector<const Technique *> chosen(const std::string &otherwise) const {
        std::vector<const Technique *> out;
        if (o_.technique.empty() && otherwise.empty()) {
            for (const Technique &technique : techniques())
                out.push_back(&technique);
            return out;
        }
        for (const std::string &name : split(o_.technique.empty() ? otherwise : o_.technique))
            out.push_back(&find_technique(name));
        return out;
    }
    void print_reference(const Instance &instance, std::int64_t length) const;
    void write_tour(const Instance &instance, const Tour &tour, std::int64_t length,
                    const std::string &how) const;
    void solve() const;
    void list_techniques() const;
    void compare() const;
    void tune() const;
    void info() const;
    void exact() const;
    void bound() const;
    void check() const;
    void generate() const;
};

void Command::print_reference(const Instance &instance, std::int64_t length) const {
    if (const auto optimum = known_optimum(instance)) {
        t_.out << "  shortest  " << thousands(optimum->length) << " (" << optimum->source
               << "); this tour is "
               << (length == optimum->length ? p_.green("as short as it can be")
                                             : fixed(gap(length, optimum->length), 2) + "% longer")
               << "\n";
        if (length < optimum->length)
            throw std::logic_error(
                "the tour is shorter than the shortest one: the file is not the instance of that name");
        return;
    }
    const std::int64_t least = lower_bound(instance);
    if (length == least) {
        t_.out << "  shortest  " << thousands(least) << ", which no tour can beat; this tour is "
               << p_.green("as short as it can be") << "\n";
        return;
    }
    t_.out << "  bound     no tour is shorter than " << thousands(least) << "; this one is at most "
           << fixed(gap(length, least), 2) << "% above the shortest\n";
}

void Command::write_tour(const Instance &instance, const Tour &tour, std::int64_t length,
                         const std::string &how) const {
    if (o_.map) {
        const std::string map = draw_map(instance, tour);
        t_.out << "\n" << (map.empty() ? "  no map: the instance has no coordinates\n" : map);
    }
    if (!o_.tour_file.empty()) {
        write_file(o_.tour_file, format_tour(tour, instance.name + ".tour",
                                             "Length " + std::to_string(length) + ", by " + how + "."));
        t_.out << "  wrote     " << o_.tour_file << "\n";
    }
    if (!o_.svg_file.empty()) {
        write_file(o_.svg_file,
                   draw_svg(instance, tour, instance.name + ", " + how + ": " + thousands(length)));
        t_.out << "  wrote     " << o_.svg_file << "\n";
    }
}

void Command::solve() const {
    need(1, 1, "solve examples/lakes.tsp --with annealing --map");
    const Instance instance = read_instance(o_.arguments[0]);
    const Technique &technique = *chosen("annealing").front();
    Settings settings;
    for (const auto &[name, value] : o_.settings)
        settings[name] = real(name, value);
    int drawn = 0;
    const auto show = [&](const Search &search) {
        std::ostringstream frame;
        frame << "  " << p_.cyan(fixed(100 * search.progress(), 1) + "%") << " of the budget  "
              << p_.bold(thousands(search.cost())) << "\n";
        if (t_.animated)
            frame << draw_map(instance, search.best());
        const std::string text = frame.str();
        if (t_.animated) {
            if (drawn > 0)
                t_.out << "\x1b[" << drawn << "A\x1b[J";
            drawn = static_cast<int>(std::count(text.begin(), text.end(), '\n'));
        }
        t_.out << text << std::flush;
    };
    // A search can improve thousands of times. A frame is drawn when the length fell by a thousandth.
    std::int64_t last = 0;
    const auto watch = [&](const Search &search) {
        if (last == 0 || static_cast<double>(search.cost()) <= static_cast<double>(last) * 0.999) {
            last = search.cost();
            show(search);
        }
    };
    const Result result = ::run(technique, instance, o_.seed, o_.budget, settings,
                                o_.watch ? std::function<void(const Search &)>(watch) : nullptr);
    t_.out << "  " << p_.bold(instance.name) << ", " << instance.cities() << " cities, by " << technique.title
           << "\n";
    t_.out << "  length    " << p_.bold(thousands(result.cost)) << "\n";
    print_reference(instance, result.cost);
    const double used = static_cast<double>(result.reads) / instance.cities();
    t_.out << "  used      " << thousands(std::llround(used)) << " of " << thousands(o_.budget)
           << " cost computations, for " << count(result.candidates, "candidate", "candidates") << "\n";
    t_.out << "  progress  " << draw_curve(result, o_.budget * instance.cities()) << "  "
           << count(static_cast<std::int64_t>(result.log.size()), "improvement", "improvements") << "\n";
    if (!o_.log_file.empty()) {
        std::ostringstream csv;
        csv << "reads,cost_computations,cost\n";
        for (const Improvement &i : result.log)
            csv << i.reads << "," << static_cast<double>(i.reads) / instance.cities() << "," << i.cost
                << "\n";
        write_file(o_.log_file, csv.str());
        t_.out << "  wrote     " << o_.log_file << "\n";
    }
    write_tour(instance, result.tour, result.cost, technique.name + " with seed " + std::to_string(o_.seed));
}

void Command::list_techniques() const {
    need(0, 0, "techniques");
    for (const Technique &technique : techniques()) {
        t_.out << p_.bold(technique.name) << "  " << technique.title << "\n";
        std::size_t width = 0;
        for (const Parameter &p : technique.parameters)
            width = std::max(width, p.name.size());
        for (const Parameter &p : technique.parameters) {
            std::ostringstream value;
            value << p.value;
            t_.out << "  " << p_.cyan(p.name) << std::string(width - p.name.size(), ' ') << "  "
                   << value.str() << std::string(value.str().size() < 5 ? 5 - value.str().size() : 0, ' ')
                   << "  " << p.help << "\n";
        }
    }
}

void Command::compare() const {
    need(1, 1000, "compare examples/lakes.tsp examples/chessboard.tsp --runs 20");
    const std::vector<const Technique *> who = chosen("");
    std::vector<Instance> instances;
    for (const std::string &name : o_.arguments)
        instances.push_back(read_instance(name));
    if (!o_.settings.empty() && who.size() > 1)
        throw std::invalid_argument("--set needs one technique here; choose it with --with");
    Settings settings;
    for (const auto &[name, value] : o_.settings)
        settings[name] = real(name, value);
    std::vector<Job> jobs;
    for (const Instance &instance : instances) {
        for (const Technique *technique : who) {
            for (int run = 0; run < o_.runs; run++)
                jobs.push_back({&instance, technique, o_.seed + run, o_.budget, settings});
        }
    }
    const std::vector<Result> results = run_all(jobs, o_.threads);
    std::size_t job = 0;
    for (const Instance &instance : instances) {
        const std::size_t first = job;
        const std::size_t last = first + who.size() * o_.runs;
        std::int64_t best = results[first].cost;
        for (std::size_t i = first; i < last; i++)
            best = std::min(best, results[i].cost);
        const auto optimum = known_optimum(instance);
        t_.out << p_.bold(instance.name) << ", " << instance.cities() << " cities, "
               << count(o_.runs, "run", "runs") << " of " << thousands(o_.budget) << " cost computations\n";
        if (optimum) {
            t_.out << "  the shortest tour has length " << thousands(optimum->length) << " ("
                   << optimum->source << "); hits are the runs that get there, and gaps are above it\n\n";
            if (best < optimum->length)
                throw std::logic_error(
                    "a tour is shorter than the shortest one: the file is not the instance of that name");
        } else {
            const std::int64_t least = lower_bound(instance);
            t_.out << "  the best tour here has length " << thousands(best)
                   << (best == least ? ", and no tour can beat it"
                                     : ", at most " + fixed(gap(best, least), 2) + "% above the shortest")
                   << "; hits are the runs that get there, and gaps are above it\n\n";
        }
        const double reference = static_cast<double>(optimum ? optimum->length : best);
        std::vector<std::vector<std::string>> rows;
        std::vector<double> medians;
        for (const Technique *technique : who) {
            std::vector<double> costs, early, half;
            int hits = 0;
            for (int run = 0; run < o_.runs; run++, job++) {
                const Result &r = results[job];
                costs.push_back(static_cast<double>(r.cost));
                hits += r.cost == reference;
                const std::int64_t reads = o_.budget * instance.cities();
                for (const auto &[part, list] :
                     {std::pair{reads / 10, &early}, std::pair{reads / 2, &half}}) {
                    const std::int64_t cost = r.cost_after(part);
                    if (cost >= 0)
                        list->push_back(static_cast<double>(cost));
                }
            }
            const auto at = [&](const std::vector<double> &list) {
                return list.size() < costs.size() ? std::string("–")
                                                  : fixed(gap(median(list), reference), 2) + "%";
            };
            medians.push_back(median(costs));
            rows.push_back({technique->name,
                            thousands(std::llround(*std::min_element(costs.begin(), costs.end()))),
                            tenths(median(costs)),
                            thousands(std::llround(*std::max_element(costs.begin(), costs.end()))),
                            std::to_string(hits), at(early), at(half), at(costs)});
        }
        const double winner = *std::min_element(medians.begin(), medians.end());
        t_.out << table(
            {"technique", "best", "median", "worst", "hits", "gap at 10%", "at 50%", "at the end"}, rows, 1,
            p_, [&](std::size_t r, std::size_t, const std::string &text) {
                return medians[r] == winner ? p_.green(text) : text;
            });
        if (&instance != &instances.back())
            t_.out << "\n";
    }
    if (!o_.csv_file.empty()) {
        write_file(o_.csv_file, runs_csv(jobs, results));
        t_.out << "\n  wrote " << o_.csv_file << ", one line per run\n";
    }
    if (!o_.curves_file.empty()) {
        write_file(o_.curves_file, curves_csv(jobs, results, o_.parts));
        t_.out << "\n  wrote " << o_.curves_file << ", " << o_.parts << " lines per run\n";
    }
}

void Command::tune() const {
    need(1, 1, "tune examples/lakes.tsp --with annealing --set hot=0.1,0.5,2");
    if (o_.technique.empty() || chosen("").size() != 1)
        throw std::invalid_argument("tune needs one technique, as in --with annealing");
    if (o_.settings.empty() || o_.settings.size() > 2)
        throw std::invalid_argument(
            "tune needs the values of one or two parameters, as in --set hot=0.1,0.5,2");
    const Instance instance = read_instance(o_.arguments[0]);
    const Technique &technique = *chosen("").front();
    std::vector<Settings> all = {{}};
    for (const auto &[name, values] : o_.settings) {
        std::vector<Settings> more;
        for (const Settings &s : all) {
            for (const std::string &value : split(values)) {
                more.push_back(s);
                more.back()[name] = real(name, value);
            }
        }
        all = more;
    }
    std::vector<Job> jobs;
    for (const Settings &settings : all) {
        for (int run = 0; run < o_.runs; run++)
            jobs.push_back({&instance, &technique, o_.seed + run, o_.budget, settings});
    }
    const std::vector<Result> results = run_all(jobs, o_.threads);
    const auto optimum = known_optimum(instance);
    const std::int64_t reference = optimum ? optimum->length : lower_bound(instance);
    t_.out << p_.bold(instance.name) << ", " << technique.title << ", " << count(o_.runs, "run", "runs")
           << " of " << thousands(o_.budget) << " cost computations\n  gaps are above "
           << (optimum ? "the shortest tour, " : "a bound that no tour can beat, ") << thousands(reference)
           << "\n\n";
    std::vector<std::string> header;
    for (const auto &[name, values] : o_.settings)
        header.push_back(name);
    header.insert(header.end(), {"best", "median", "gap"});
    std::vector<std::vector<std::string>> rows;
    std::vector<double> medians;
    for (std::size_t i = 0; i < all.size(); i++) {
        std::vector<double> costs;
        for (int run = 0; run < o_.runs; run++)
            costs.push_back(static_cast<double>(results[i * o_.runs + run].cost));
        medians.push_back(median(costs));
        std::vector<std::string> row;
        for (const auto &[name, values] : o_.settings) {
            std::ostringstream value;
            value << all[i].at(name);
            row.push_back(value.str());
        }
        row.insert(row.end(), {thousands(std::llround(*std::min_element(costs.begin(), costs.end()))),
                               tenths(medians.back()),
                               fixed(gap(medians.back(), static_cast<double>(reference)), 2) + "%"});
        rows.push_back(row);
    }
    const double winner = *std::min_element(medians.begin(), medians.end());
    t_.out << table(header, rows, o_.settings.size(), p_,
                    [&](std::size_t r, std::size_t, const std::string &text) {
                        return medians[r] == winner ? p_.green(text) : text;
                    });
}

void Command::info() const {
    need(1, 1, "info examples/lakes.tsp");
    const Instance instance = read_instance(o_.arguments[0]);
    const int n = instance.cities();
    int least = instance.distance(0, 1), most = least;
    double sum = 0;
    for (int a = 0; a < n; a++) {
        for (int b = a + 1; b < n; b++) {
            least = std::min(least, instance.distance(a, b));
            most = std::max(most, instance.distance(a, b));
            sum += instance.distance(a, b);
        }
    }
    t_.out << p_.bold(instance.name) << "\n";
    if (!instance.comment.empty())
        t_.out << "  " << instance.comment << "\n";
    t_.out << "  cities     " << n << "\n  distances  " << instance.weight_type << ", from "
           << thousands(least) << " to " << thousands(most) << ", " << fixed(sum / (0.5 * n * (n - 1)), 1)
           << " on average\n";
    t_.out << "  tours      (n-1)!/2, about 10^"
           << std::llround((std::lgamma(n) - std::log(2)) / std::log(10)) << "\n";
    const auto optimum = known_optimum(instance);
    t_.out << "  shortest   "
           << (optimum ? thousands(optimum->length) + " (" + optimum->source + ")" : "not known") << "\n";
}

void Command::exact() const {
    need(1, 1, "exact examples/cafes.tsp");
    const Instance instance = read_instance(o_.arguments[0]);
    const Tour tour = solve_exactly(instance);
    const std::int64_t length = check_tour(instance, tour);
    t_.out << "  the shortest tour of " << p_.bold(instance.name) << " has length "
           << p_.green(thousands(length)) << "\n ";
    for (const int city : tour)
        t_.out << " " << city + 1;
    t_.out << "\n";
    write_tour(instance, tour, length, "exact solution");
}

void Command::bound() const {
    need(1, 1, "bound examples/lakes.tsp");
    const Instance instance = read_instance(o_.arguments[0]);
    t_.out << "  no tour of " << p_.bold(instance.name) << " is shorter than "
           << p_.green(thousands(lower_bound(instance))) << "\n";
}

void Command::check() const {
    need(2, 2, "check examples/cafes.tsp build/cafes.tour");
    const Instance instance = read_instance(o_.arguments[0]);
    const Tour tour = read(o_.arguments[1], parse_tour);
    const std::int64_t length = check_tour(instance, tour);
    t_.out << "  " << p_.green("✔") << " the tour visits each of the " << instance.cities()
           << " cities once; its length is " << p_.bold(thousands(length)) << "\n";
    print_reference(instance, length);
}

void Command::generate() const {
    need(2, 2, "generate uniform 100 --seed 7");
    const int cities = static_cast<int>(whole("the number of cities", o_.arguments[1], 4, max_cities));
    t_.out << format_instance(generate_instance(o_.arguments[0], cities, o_.seed));
}

int Command::run(const std::string &name) {
    if (name == "solve")
        solve();
    else if (name == "techniques")
        list_techniques();
    else if (name == "compare")
        compare();
    else if (name == "tune")
        tune();
    else if (name == "info")
        info();
    else if (name == "exact")
        exact();
    else if (name == "bound")
        bound();
    else if (name == "check")
        check();
    else if (name == "generate")
        generate();
    else if (name == "demo")
        return run_demo({t_.out, t_.err, t_.colour && o_.colour, t_.animated});
    else if (name == "help" || name == "--help" || name == "-h")
        t_.out << usage;
    else
        throw std::invalid_argument("unknown command \"" + name + "\"; tsp help lists the commands");
    return exit_ok;
}

} // namespace

int run_command(const std::vector<std::string> &arguments, const Terminal &terminal) {
    if (arguments.empty()) {
        terminal.err << usage;
        return exit_error;
    }
    const Paint paint(terminal.colour);
    try {
        const Options options = parse_options(arguments);
        return Command(options, terminal).run(arguments[0]);
    } catch (const FileError &error) {
        terminal.err << error.file << ":" << error.line << ": " << paint.red("error:") << " " << error.message
                     << "\n";
        if (!error.text.empty())
            terminal.err << "  " << error.text << "\n";
    } catch (const std::exception &error) {
        terminal.err << paint.red("tsp:") << " " << error.what() << "\n";
    }
    return exit_error;
}
