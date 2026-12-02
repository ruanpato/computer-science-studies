#include "search.hpp"

#include "techniques.hpp"

#include <cmath>
#include <sstream>

namespace {

Parameter neighbours(int value) {
    return {"neighbours",
            static_cast<double>(value),
            1,
            max_cities,
            true,
            "only the roads from a city to this many nearest ones"};
}

const Parameter nearest_start = {
    "start", 1, 0, 1, true, "0 starts from a random tour, 1 from a nearest-neighbour one"};

// The two evolutionary techniques are one algorithm with other values.
std::vector<Parameter> evolution(double polish) {
    return {{"population", 20, 2, 1e6, true, "tours that are alive"},
            {"tournament", 3, 1, 1e6, true, "how many are drawn for each parent; the best of them is it"},
            {"mutation", 0.8, 0, 1, false, "the chance that a child has a piece turned around"},
            {"operator", 0, 0, 1, true, "0 recombines the edges of the parents, 1 the order of the cities"},
            {"polish", polish, 0, 1, false, "the chance that a child goes through the local search"},
            neighbours(20)};
}

std::string number(double value) {
    std::ostringstream out;
    out << value;
    return out.str();
}

} // namespace

const std::vector<Technique> &techniques() {
    static const std::vector<Technique> all = {
        {"random", "random search", {}, random_search},
        {"nearest", "greedy construction, to the nearest neighbour", {}, nearest_neighbour},
        {"local",
         "monotone local search with 2-opt and restarts",
         {neighbours(20), nearest_start},
         local_search},
        {"tabu",
         "tabu search with 2-opt",
         {neighbours(20),
          nearest_start,
          {"tenure", 20, 0, 1e6, true,
           "for how many steps a road that was taken out cannot come back, at least"},
          {"spread", 50, 0, 1e6, true, "up to how many steps more, drawn each time"}},
         tabu_search},
        {"annealing",
         "simulated annealing with 2-opt",
         {neighbours(20),
          nearest_start,
          {"hot", 1, 1e-9, 1e6, false, "the first temperature, in mean roads of the first tour"},
          {"cold", 0.05, 1e-9, 1e6, false, "the last temperature, in the same unit"}},
         simulated_annealing},
        {"ants",
         "ant colony optimisation, the MAX-MIN ant system",
         {neighbours(10),
          {"ants", 10, 1, 1e5, true, "tours per iteration"},
          {"alpha", 1, 0, 20, false, "the weight of the pheromone"},
          {"beta", 3, 0, 20, false, "the weight of being near"},
          {"rho", 0.3, 1e-6, 1, false, "the part of the pheromone that evaporates at each iteration"}},
         ant_colony},
        {"evolution", "evolutionary algorithm with edge recombination", evolution(0), evolutionary_algorithm},
        {"memetic", "memetic algorithm, the evolutionary one with a local search on some children",
         evolution(0.1), evolutionary_algorithm},
    };
    return all;
}

const Technique &find_technique(const std::string &name) {
    std::string names;
    for (const Technique &t : techniques()) {
        if (t.name == name)
            return t;
        names += (names.empty() ? "" : ", ") + t.name;
    }
    throw std::invalid_argument("there is no technique \"" + name + "\"; there are " + names);
}

std::int64_t Result::cost_after(std::int64_t reads) const {
    std::int64_t cost = -1;
    for (const Improvement &i : log) {
        if (i.reads > reads)
            break;
        cost = i.cost;
    }
    return cost;
}

Result run(const Technique &technique, const Instance &instance, std::uint64_t seed, std::int64_t budget,
           const Settings &given, const std::function<void(const Search &)> &on_improvement) {
    Settings settings;
    for (const Parameter &p : technique.parameters)
        settings[p.name] = p.value;
    for (const auto &[name, value] : given) {
        if (settings.count(name) == 0)
            throw std::invalid_argument(technique.name + " has no parameter \"" + name + "\"");
        settings[name] = value;
    }
    for (const Parameter &p : technique.parameters) {
        const double value = settings[p.name];
        if (!(value >= p.least && value <= p.most) || (p.whole && value != std::floor(value)))
            throw std::invalid_argument(p.name + " of " + technique.name + " is a " +
                                        (p.whole ? "whole " : "") + "number from " + number(p.least) +
                                        " to " + number(p.most) + ", and not " + number(value));
    }
    if (budget < 1 || budget > INT64_MAX / max_cities)
        throw std::invalid_argument("the budget is a number of cost computations from 1 up");
    Search search(instance, seed, budget, settings);
    search.on_improvement = on_improvement;
    try {
        technique.search(search);
    } catch (const OutOfBudget &) {
    }
    if (search.best().empty())
        throw std::invalid_argument("the budget ended before " + technique.name + " had its first tour; " +
                                    std::to_string(2 * instance.cities()) +
                                    " cost computations are enough for it");
    if (check_tour(instance, search.best()) != search.cost())
        throw std::logic_error(technique.name + " reported a length that its tour does not have");
    Result result;
    result.tour = search.best();
    result.cost = search.cost();
    result.reads = search.reads();
    result.candidates = search.candidates();
    result.log = search.log();
    return result;
}
