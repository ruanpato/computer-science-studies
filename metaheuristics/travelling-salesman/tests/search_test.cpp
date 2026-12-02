// What every technique promises, and the pieces that they are made of.
#include "check.hpp"
#include "experiment.hpp"
#include "reference.hpp"
#include "search.hpp"
#include "support.hpp"
#include "techniques.hpp"

#include <algorithm>
#include <set>

namespace {

struct Case {
    std::string name;
    Instance instance;
};

std::vector<Case> cases() {
    std::vector<Case> out;
    for (const int n : {3, 4, 5, 6, 9, 12})
        out.push_back({"points " + std::to_string(n), random_points(n, n)});
    for (const int n : {3, 4, 7, 10})
        out.push_back({"matrix " + std::to_string(n), random_matrix(n, n)});
    out.push_back({"one place", Instance(8)});
    out.push_back({"uniform 40", generate_instance("uniform", 40, 1)});
    out.push_back({"clusters 45", generate_instance("clusters", 45, 1)});
    out.push_back({"circle 30", generate_instance("circle", 30, 1)});
    out.push_back({"grid 36", generate_instance("grid", 36, 1)});
    out.push_back({"matrix 40", random_matrix(40, 1)});
    return out;
}

// The roads of a tour, each with the smaller city first.
std::set<std::pair<int, int>> roads(const Tour &tour) {
    std::set<std::pair<int, int>> out;
    for (std::size_t i = 0; i < tour.size(); i++) {
        const int a = tour[i], b = tour[(i + 1) % tour.size()];
        out.insert({std::min(a, b), std::max(a, b)});
    }
    return out;
}

bool is_permutation(const Tour &tour, int n) {
    Tour sorted = tour;
    std::sort(sorted.begin(), sorted.end());
    for (int i = 0; i < n; i++) {
        if (static_cast<int>(sorted.size()) != n || sorted[i] != i)
            return false;
    }
    return true;
}

bool same(const Result &a, const Result &b) {
    return a.tour == b.tour && a.cost == b.cost && a.reads == b.reads && a.candidates == b.candidates &&
           a.log.size() == b.log.size() &&
           std::equal(a.log.begin(), a.log.end(), b.log.begin(),
                      [](const Improvement &x, const Improvement &y) {
                          return x.reads == y.reads && x.cost == y.cost;
                      });
}

} // namespace

TEST("every technique returns a tour of all the cities with the length that it has, within the budget, with "
     "a log that "
     "only goes down, and never below the shortest tour") {
    for (const Case &c : cases()) {
        const int n = c.instance.cities();
        const auto optimum = known_optimum(c.instance);
        const std::int64_t least = optimum ? optimum->length : lower_bound(c.instance);
        for (const Technique &technique : techniques()) {
            for (std::uint64_t seed = 1; seed <= 3; seed++) {
                const std::int64_t budget = seed == 1 ? 2 * n : 600;
                const Result r = run(technique, c.instance, seed, budget);
                const std::string where = c.name + ", " + technique.name + ", seed " + std::to_string(seed);
                CHECK(check_tour(c.instance, r.tour) == r.cost) << where;
                CHECK(r.cost >= least) << where << r.cost << least;
                CHECK(r.reads > 0 && r.reads <= budget * n) << where << r.reads;
                CHECK(!r.log.empty() && r.log.back().cost == r.cost && r.log.back().reads <= r.reads)
                    << where;
                for (std::size_t i = 1; i < r.log.size(); i++)
                    CHECK(r.log[i].cost < r.log[i - 1].cost && r.log[i].reads >= r.log[i - 1].reads)
                        << where << i;
            }
        }
    }
}

TEST("the same seed gives the same result, down to the log, and other seeds give others") {
    const Instance instance = generate_instance("uniform", 40, 2);
    for (const Technique &technique : techniques()) {
        const Result first = run(technique, instance, 5, 500);
        CHECK(same(first, run(technique, instance, 5, 500))) << technique.name;
        bool different = false;
        for (std::uint64_t seed = 6; seed < 12; seed++)
            different = different || !same(first, run(technique, instance, seed, 500));
        CHECK(different) << technique.name;
    }
}

TEST("a search with a smaller budget is the beginning of the one with a larger budget") {
    const Instance instance = generate_instance("uniform", 40, 3);
    for (const Technique &technique : techniques()) {
        if (technique.name == "annealing")
            continue; // its temperature follows the part of the budget that is gone
        const Result full = run(technique, instance, 1, 2000);
        for (const std::int64_t budget : {100, 321, 1000}) {
            const Result part = run(technique, instance, 1, budget);
            CHECK(part.cost == full.cost_after(budget * 40)) << technique.name << budget << part.cost;
        }
    }
}

TEST("the budget counts n reads for the length of a tour and 4 for a change by 2-opt, and stops the search "
     "at once") {
    const Instance instance = random_points(10, 1);
    const Settings none;
    Search search(instance, 1, 3, none);
    const Tour tour = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
    CHECK(search.length(tour) == check_tour(instance, tour) && search.reads() == 10 &&
          search.candidates() == 1);
    for (int i = 0; i < 4; i++)
        search.distance(i, i + 1);
    CHECK(search.reads() == 14 && search.progress() == 14.0 / 30);
    search.charge(16);
    const auto over = [&](auto action) {
        try {
            action();
        } catch (const OutOfBudget &) {
            return true;
        }
        return false;
    };
    CHECK(over([&] { search.distance(0, 1); }) && over([&] { search.charge(1); }) && search.reads() == 30);
    const Result random = run(find_technique("random"), instance, 1, 250);
    CHECK(random.candidates == 250 && random.reads == 2500) << "random search spends n reads per tour";
    const Result nearest = run(find_technique("nearest"), instance, 1, 250);
    CHECK(nearest.candidates == 10 && nearest.reads == 10 * (45 + 1))
        << "one tour per city, with n(n-1)/2 + 1 reads";
}

TEST("a look at a number kept from a distance is paid for as a distance") {
    const Instance instance = random_points(12, 1);
    const std::int64_t n = 12, pairs = n * (n - 1) / 2;
    const std::int64_t first = pairs + 1; // the nearest-neighbour tour
    // An ant whose list has every city looks at all that are left, n-1 and then n-2 and so on, and then adds
    // its tour.
    const Result ants = run(find_technique("ants"), instance, 1, 5000, {{"neighbours", 11}});
    const std::int64_t spent = ants.reads - first - 2 * pairs;
    CHECK(spent / (pairs + n) == ants.candidates - 1) << spent << ants.candidates;
    // A move that annealing tries takes 4 reads, and one that changes nothing takes 1.
    const Result annealing = run(find_technique("annealing"), instance, 1, 5000);
    const std::int64_t tried = annealing.reads - first - pairs;
    CHECK(tried >= 4 * (annealing.candidates - 1) && tried < 6 * annealing.candidates)
        << tried << annealing.candidates;
}

TEST("on small instances the searches that go on from tour to tour find the shortest one") {
    for (int seed = 1; seed <= 15; seed++) {
        const Instance instance = random_points(5 + seed % 5, seed);
        const std::int64_t shortest = check_tour(instance, solve_exactly(instance));
        for (const std::string name : {"local", "tabu", "annealing", "ants", "evolution", "memetic"}) {
            const Result r = run(find_technique(name), instance, seed, 3000);
            CHECK(r.cost == shortest) << name << "seed" << seed << r.cost << shortest;
        }
    }
}

TEST("a move of 2-opt changes the length by what was computed, in both directions, and leaves a tour") {
    for (int seed = 1; seed <= 60; seed++) {
        const int n = 4 + seed % 11;
        const Instance instance = random_matrix(n, seed);
        Random random(seed);
        const Tour start = random.permutation(n);
        TwoOpt tour(start, check_tour(instance, start));
        for (int i = 0; i < 50; i++) {
            const Move m = tour.move(random.below(n), random.below(n), random.below(2) == 1);
            if (m.a == m.c)
                continue;
            const auto before = roads(tour.tour());
            const std::int64_t change = static_cast<std::int64_t>(instance.distance(m.a, m.c)) +
                                        instance.distance(m.b, m.d) - instance.distance(m.a, m.b) -
                                        instance.distance(m.c, m.d);
            tour.make(m, change);
            CHECK(check_tour(instance, tour.tour()) == tour.length()) << "seed" << seed << "move" << i;
            auto expected = before;
            if (TwoOpt::changes(m)) {
                expected.erase({std::min(m.a, m.b), std::max(m.a, m.b)});
                expected.erase({std::min(m.c, m.d), std::max(m.c, m.d)});
                expected.insert({std::min(m.a, m.c), std::max(m.a, m.c)});
                expected.insert({std::min(m.b, m.d), std::max(m.b, m.d)});
            }
            CHECK(roads(tour.tour()) == expected) << "seed" << seed << "move" << i;
            for (int city = 0; city < n; city++)
                CHECK(tour.previous(tour.next(city)) == city) << "seed" << seed;
        }
    }
}

TEST("where the local search stops, no pair of roads can be exchanged for a shorter one") {
    const Settings none;
    for (int seed = 1; seed <= 30; seed++) {
        const int n = 5 + seed;
        const Instance instance = seed % 2 == 0 ? random_matrix(n, seed) : random_points(n, seed);
        Search search(instance, seed, 1000000, none);
        const auto near = nearest_cities(search, n);
        const Tour start = search.random.permutation(n);
        const std::int64_t length = search.length(start);
        TwoOpt tour(start, length);
        descend(search, near, tour);
        CHECK(check_tour(instance, tour.tour()) == tour.length() && tour.length() <= length)
            << "seed" << seed;
        const Tour &t = tour.tour();
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                const int a = t[i], b = t[i + 1], c = t[j], d = t[(j + 1) % n];
                CHECK(instance.distance(a, c) + instance.distance(b, d) >=
                      instance.distance(a, b) + instance.distance(c, d))
                    << "seed" << seed << i << j;
            }
        }
    }
}

TEST("the lists of near cities are in order, and the nearest neighbour takes the nearest one that is left") {
    const Settings none;
    const Instance instance = random_matrix(30, 4);
    Search search(instance, 1, 1000, none);
    const auto near = nearest_cities(search, 7);
    CHECK(search.reads() == 30 * 29 / 2);
    for (int a = 0; a < 30; a++) {
        CHECK(near[a].size() == 7);
        const int last = instance.distance(a, near[a].back());
        int nearer = 0;
        for (int b = 0; b < 30; b++)
            nearer += b != a && instance.distance(a, b) < last;
        CHECK(nearer < 7) << "city" << a;
        for (int i = 1; i < 7; i++)
            CHECK(instance.distance(a, near[a][i - 1]) <= instance.distance(a, near[a][i])) << "city" << a;
    }
    Tour tour;
    const std::int64_t length = nearest_neighbour_tour(search, 3, tour);
    CHECK(tour[0] == 3 && check_tour(instance, tour) == length);
    for (int i = 0; i + 1 < 30; i++) {
        for (int j = i + 1; j < 30; j++)
            CHECK(instance.distance(tour[i], tour[i + 1]) <= instance.distance(tour[i], tour[j])) << i << j;
    }
}

TEST("recombination by edges takes its roads from the parents, and recombination by order keeps a piece of "
     "the mother") {
    Random random(3);
    int foreign = 0, total = 0;
    for (int i = 0; i < 300; i++) {
        const int n = 3 + i % 30;
        const Tour mother = random.permutation(n), father = random.permutation(n);
        const Tour child = recombine_edges(random, mother, father);
        CHECK(is_permutation(child, n)) << n;
        const auto of_mother = roads(mother), of_father = roads(father);
        for (const auto &road : roads(child)) {
            total++;
            foreign += of_mother.count(road) == 0 && of_father.count(road) == 0;
        }
        CHECK(roads(recombine_edges(random, mother, mother)) == of_mother)
            << n << "the child of a tour with itself";

        const Tour ordered = recombine_order(random, mother, father);
        CHECK(is_permutation(ordered, n)) << n;
        CHECK(recombine_order(random, mother, mother) == mother) << n;
        int kept = 0;
        for (int j = 0; j < n; j++)
            kept += ordered[j] == mother[j];
        CHECK(kept >= 1) << n;
    }
    CHECK(foreign < total / 10) << foreign << "of" << total << "roads are in neither parent";
}

TEST("settings that do not exist, values out of range and budgets that are too small are refused, with what "
     "to do") {
    const Instance instance = random_points(20, 1);
    const auto message = [&](const std::string &name, std::int64_t budget, const Settings &settings) {
        return message_of([&] { run(find_technique(name), instance, 1, budget, settings); });
    };
    CHECK(contains(message("tabu", 100, {{"warmth", 1}}), "tabu has no parameter \"warmth\""));
    CHECK(contains(message("annealing", 100, {{"hot", 0}}), "hot of annealing is a number from"));
    CHECK(contains(message("ants", 100, {{"ants", 2.5}}), "ants of ants is a whole number from 1"));
    CHECK(contains(message("nearest", 1, {}), "40 cost computations are enough for it"));
    CHECK(contains(message("random", 0, {}), "from 1 up"));
    CHECK(contains(message_of([] { find_technique("magic"); }),
                   "there are random, nearest, local, tabu, annealing"));
    for (const Technique &technique : techniques())
        CHECK(message(technique.name, 40, {}).empty()) << technique.name;
}

TEST("every parameter can go to the ends of its range without breaking a promise") {
    const Instance instance = random_points(15, 2);
    for (const Technique &technique : techniques()) {
        for (const Parameter &p : technique.parameters) {
            for (const double value :
                 {p.least, std::min(p.most, 400.0), p.whole ? p.least + 1 : p.value / 2}) {
                if (value > p.most || value < p.least)
                    continue;
                const Result r = run(technique, instance, 1, 800, {{p.name, value}});
                CHECK(check_tour(instance, r.tour) == r.cost) << technique.name << p.name << value;
            }
        }
    }
}

TEST("the results of many runs do not depend on the number of threads") {
    const Instance instance = generate_instance("clusters", 30, 1);
    std::vector<Job> jobs;
    for (const Technique &technique : techniques()) {
        for (std::uint64_t seed = 1; seed <= 4; seed++)
            jobs.push_back({&instance, &technique, seed, 300, {}});
    }
    const std::vector<Result> one = run_all(jobs, 1), many = run_all(jobs, 7);
    for (std::size_t i = 0; i < jobs.size(); i++)
        CHECK(same(one[i], many[i])) << jobs[i].technique->name << jobs[i].seed;
    CHECK(runs_csv(jobs, one) == runs_csv(jobs, many));
    jobs[3].budget = 0;
    CHECK(contains(message_of([&] { run_all(jobs, 2); }), "from 1 up")) << "an error in a thread comes out";
}

TEST("the median and the gap of some numbers") {
    CHECK(median({3, 1, 2}) == 2 && median({4, 1, 3, 2}) == 2.5 && median({7}) == 7);
    CHECK(gap(110, 100) == 10 && gap(100, 100) == 0 && gap(5, 0) == 0);
}

TEST("the idea behind each technique is worth something: without it, the tours are longer") {
    const Instance instance = generate_instance("uniform", 60, 5);
    const auto mean = [&](const std::string &name, const Settings &settings) {
        double sum = 0;
        for (std::uint64_t seed = 1; seed <= 12; seed++)
            sum += static_cast<double>(run(find_technique(name), instance, seed, 3000, settings).cost) / 12;
        return sum;
    };
    // Tabu search makes few steps, since it looks at all the moves for each one; with short lists it makes
    // more.
    const double memory = mean("tabu", {{"neighbours", 6}, {"tenure", 10}, {"spread", 20}});
    const double no_memory = mean("tabu", {{"neighbours", 6}, {"tenure", 0}, {"spread", 0}});
    CHECK(memory < 0.99 * no_memory) << "tabu search that forgets at once:" << memory << no_memory;
    const double warm = mean("annealing", {}), frozen = mean("annealing", {{"hot", 1e-9}, {"cold", 1e-9}});
    CHECK(warm < 0.99 * frozen) << "annealing that is cold from the start:" << warm << frozen;
    const double trail = mean("ants", {}), no_trail = mean("ants", {{"alpha", 0}});
    CHECK(trail < 0.95 * no_trail) << "ants that do not smell the pheromone:" << trail << no_trail;
    const double parents = mean("evolution", {}), random = mean("random", {});
    CHECK(parents < 0.5 * random) << "parents against random tours:" << parents << random;
    const double polished = mean("memetic", {}), restarts = mean("local", {});
    CHECK(polished < restarts) << "descents from children against descents from new tours:" << polished
                               << restarts;
}
