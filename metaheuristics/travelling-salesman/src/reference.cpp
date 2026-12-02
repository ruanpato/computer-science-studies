#include "reference.hpp"

#include "random.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <map>
#include <numeric>

namespace {

const std::string by_construction = "The shortest tour has length ";

double hundredths(double x) {
    return std::round(x * 100) / 100;
}

// The optima that https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSP-BEST.html lists for the
// instances that can be read here, with the number of cities. The one of dsj1000 is for CEIL_2D, the function
// in its file.
struct Published {
    int cities;
    std::int64_t length;
};

const std::map<std::string, Published> &published_optima() {
    static const std::map<std::string, Published> optima = {
        {"a280", {280, 2579}},      {"ali535", {535, 202339}},   {"att48", {48, 10628}},
        {"att532", {532, 27686}},   {"bayg29", {29, 1610}},      {"bays29", {29, 2020}},
        {"berlin52", {52, 7542}},   {"bier127", {127, 118282}},  {"brazil58", {58, 25395}},
        {"brg180", {180, 1950}},    {"burma14", {14, 3323}},     {"ch130", {130, 6110}},
        {"ch150", {150, 6528}},     {"d198", {198, 15780}},      {"d493", {493, 35002}},
        {"d657", {657, 48912}},     {"d1291", {1291, 50801}},    {"d1655", {1655, 62128}},
        {"d2103", {2103, 80450}},   {"dantzig42", {42, 699}},    {"dsj1000", {1000, 18660188}},
        {"eil51", {51, 426}},       {"eil76", {76, 538}},        {"eil101", {101, 629}},
        {"fl417", {417, 11861}},    {"fl1400", {1400, 20127}},   {"fl1577", {1577, 22249}},
        {"fl3795", {3795, 28772}},  {"fnl4461", {4461, 182566}}, {"fri26", {26, 937}},
        {"gil262", {262, 2378}},    {"gr17", {17, 2085}},        {"gr21", {21, 2707}},
        {"gr24", {24, 1272}},       {"gr48", {48, 5046}},        {"gr96", {96, 55209}},
        {"gr120", {120, 6942}},     {"gr137", {137, 69853}},     {"gr202", {202, 40160}},
        {"gr229", {229, 134602}},   {"gr431", {431, 171414}},    {"gr666", {666, 294358}},
        {"hk48", {48, 11461}},      {"kroA100", {100, 21282}},   {"kroA150", {150, 26524}},
        {"kroA200", {200, 29368}},  {"kroB100", {100, 22141}},   {"kroB150", {150, 26130}},
        {"kroB200", {200, 29437}},  {"kroC100", {100, 20749}},   {"kroD100", {100, 21294}},
        {"kroE100", {100, 22068}},  {"lin105", {105, 14379}},    {"lin318", {318, 42029}},
        {"nrw1379", {1379, 56638}}, {"p654", {654, 34643}},      {"pa561", {561, 2763}},
        {"pcb442", {442, 50778}},   {"pcb1173", {1173, 56892}},  {"pcb3038", {3038, 137694}},
        {"pr76", {76, 108159}},     {"pr107", {107, 44303}},     {"pr124", {124, 59030}},
        {"pr136", {136, 96772}},    {"pr144", {144, 58537}},     {"pr152", {152, 73682}},
        {"pr226", {226, 80369}},    {"pr264", {264, 49135}},     {"pr299", {299, 48191}},
        {"pr439", {439, 107217}},   {"pr1002", {1002, 259045}},  {"pr2392", {2392, 378032}},
        {"rat99", {99, 1211}},      {"rat195", {195, 2323}},     {"rat575", {575, 6773}},
        {"rat783", {783, 8806}},    {"rd100", {100, 7910}},      {"rd400", {400, 15281}},
        {"rl1304", {1304, 252948}}, {"rl1323", {1323, 270199}},  {"rl1889", {1889, 316536}},
        {"si175", {175, 21407}},    {"si535", {535, 48450}},     {"si1032", {1032, 92650}},
        {"st70", {70, 675}},        {"swiss42", {42, 1273}},     {"ts225", {225, 126643}},
        {"tsp225", {225, 3916}},    {"u159", {159, 42080}},      {"u574", {574, 36905}},
        {"u724", {724, 41910}},     {"u1060", {1060, 224094}},   {"u1432", {1432, 152970}},
        {"u1817", {1817, 57201}},   {"u2152", {2152, 64253}},    {"u2319", {2319, 234256}},
        {"ulysses16", {16, 6859}},  {"ulysses22", {22, 7013}},   {"vm1084", {1084, 239297}},
        {"vm1748", {1748, 336556}},
    };
    return optima;
}

} // namespace

Instance generate_instance(const std::string &kind, int cities, std::uint64_t seed) {
    if (kind != "uniform" && kind != "clusters" && kind != "circle" && kind != "grid")
        throw std::invalid_argument("there is no kind \"" + kind +
                                    "\"; there are uniform, clusters, circle and grid");
    if (cities < 4 || cities > max_cities)
        throw std::invalid_argument("an instance has from 4 to " + std::to_string(max_cities) + " cities");
    if (kind == "grid" && cities % 2 != 0)
        throw std::invalid_argument(
            "a grid has an even number of cities, so that its shortest tour is known");
    Random random(seed);
    Instance instance(cities);
    instance.name = kind + "-" + std::to_string(cities) + "-" + std::to_string(seed);
    instance.comment =
        "tsp generate " + kind + " " + std::to_string(cities) + " --seed " + std::to_string(seed) + ".";
    std::vector<Point> &points = instance.points;
    if (kind == "uniform") {
        for (int i = 0; i < cities; i++)
            points.push_back({hundredths(random.real() * 1000), hundredths(random.real() * 1000), 0});
    } else if (kind == "clusters") {
        std::vector<Point> centres(std::max(2, cities / 20));
        for (Point &c : centres)
            c = {random.real() * 1000, random.real() * 1000, 0};
        for (int i = 0; i < cities; i++) {
            // The sum of a few uniform numbers is close to a normal one, and the same on every machine.
            const Point &c = centres[random.below(static_cast<int>(centres.size()))];
            double dx = 0, dy = 0;
            for (int j = 0; j < 6; j++) {
                dx += random.real() - 0.5;
                dy += random.real() - 0.5;
            }
            points.push_back({hundredths(c.x + 50 * dx), hundredths(c.y + 50 * dy), 0});
        }
    } else if (kind == "circle") {
        const double radius = 20.0 * cities;
        for (int i = 0; i < cities; i++) {
            const double angle = 2 * std::acos(-1.0) * i / cities;
            points.push_back({hundredths(radius * std::cos(angle)), hundredths(radius * std::sin(angle)), 0});
        }
    } else {
        int rows = static_cast<int>(std::sqrt(static_cast<double>(cities)));
        while (cities % rows != 0)
            rows--;
        const int columns = cities / rows;
        for (int i = 0; i < cities; i++)
            points.push_back({100.0 * (i % columns), 100.0 * (i / columns), 0});
    }
    Tour around(cities);
    std::iota(around.begin(), around.end(), 0);
    if (kind == "circle") {
        instance.measure("EUC_2D");
        instance.comment += " " + by_construction + std::to_string(check_tour(instance, around)) + ".";
    }
    if (kind == "grid")
        instance.comment += " " + by_construction + std::to_string(100LL * cities) + ".";
    random.shuffle(points); // the numbers of the cities do not give the tour away
    instance.measure("EUC_2D");
    return instance;
}

Tour solve_exactly(const Instance &instance) {
    const int n = instance.cities();
    if (n > max_exact_cities)
        throw std::invalid_argument("the exact solution takes up to " + std::to_string(max_exact_cities) +
                                    " cities, and this instance has " + std::to_string(n));
    // best[set][last] is the length of the shortest path that starts in city n-1, visits the cities of the
    // set and ends in the last one.
    const int others = n - 1;
    const std::size_t sets = std::size_t{1} << others;
    const std::int64_t infinite = std::numeric_limits<std::int64_t>::max() / 2;
    std::vector<std::int64_t> best(sets * others, infinite);
    std::vector<signed char> before(sets * others, -1);
    for (int city = 0; city < others; city++)
        best[(std::size_t{1} << city) * others + city] = instance.distance(others, city);
    for (std::size_t set = 1; set < sets; set++) {
        for (int last = 0; last < others; last++) {
            const std::int64_t length = best[set * others + last];
            if (length >= infinite)
                continue;
            for (int next = 0; next < others; next++) {
                if (set >> next & 1)
                    continue;
                const std::size_t to = (set | std::size_t{1} << next) * others + next;
                if (length + instance.distance(last, next) < best[to]) {
                    best[to] = length + instance.distance(last, next);
                    before[to] = static_cast<signed char>(last);
                }
            }
        }
    }
    std::size_t set = sets - 1;
    int last = 0;
    for (int city = 1; city < others; city++) {
        if (best[set * others + city] + instance.distance(city, others) <
            best[set * others + last] + instance.distance(last, others))
            last = city;
    }
    Tour tour = {others};
    while (last >= 0) {
        tour.push_back(last);
        const int previous = before[set * others + last];
        set &= ~(std::size_t{1} << last);
        last = previous;
    }
    return tour;
}

std::int64_t lower_bound(const Instance &instance, int rounds) {
    const int n = instance.cities();
    if (rounds == 0)
        rounds = std::clamp(1'500'000'000 / (n * n), 1000, 5000);
    // The size of a step follows the distance to the length of some tour, here one by the nearest neighbour.
    std::int64_t above = 0;
    std::vector<bool> inside(n, false);
    for (int i = 0, city = 0; i < n; i++) {
        inside[city] = true;
        int next = -1;
        for (int b = 0; b < n; b++) {
            if (!inside[b] && (next < 0 || instance.distance(city, b) < instance.distance(city, next)))
                next = b;
        }
        above += instance.distance(city, next < 0 ? 0 : next);
        city = next;
    }
    std::vector<double> price(n, 0), near(n);
    std::vector<int> parent(n), degree(n), last_degree(n, 2);
    double best = 0, size = 1;
    int since = 0; // rounds without a better bound
    for (int round = 0; round < rounds; round++) {
        // The smallest tree on the cities from 1 on, by Prim, where a road costs its length and the prices of
        // its ends.
        const auto cost = [&](int a, int b) { return instance.distance(a, b) + price[a] + price[b]; };
        std::fill(degree.begin(), degree.end(), 0);
        std::fill(inside.begin(), inside.end(), false);
        double total = 0;
        inside[1] = true;
        for (int b = 2; b < n; b++) {
            near[b] = cost(1, b);
            parent[b] = 1;
        }
        for (int i = 2; i < n; i++) {
            int next = -1;
            for (int b = 2; b < n; b++) {
                if (!inside[b] && (next < 0 || near[b] < near[next]))
                    next = b;
            }
            inside[next] = true;
            total += near[next];
            degree[next]++;
            degree[parent[next]]++;
            for (int b = 2; b < n; b++) {
                if (!inside[b] && cost(next, b) < near[b]) {
                    near[b] = cost(next, b);
                    parent[b] = next;
                }
            }
        }
        // City 0 is joined by its two cheapest roads.
        int first = -1, second = -1;
        for (int b = 1; b < n; b++) {
            if (first < 0 || cost(0, b) < cost(0, first)) {
                second = first;
                first = b;
            } else if (second < 0 || cost(0, b) < cost(0, second)) {
                second = b;
            }
        }
        total += cost(0, first) + cost(0, second);
        degree[0] = 2;
        degree[first]++;
        degree[second]++;
        // A tour has two roads at each city and pays each price twice.
        for (const double p : price)
            total -= 2 * p;
        if (total > best) {
            best = total;
            since = 0;
        } else if (++since == 50) {
            size *= 0.8;
            since = 0;
        }
        double wrong = 0;
        for (const int d : degree)
            wrong += (d - 2) * (d - 2);
        if (wrong == 0)
            break; // the tree is a tour, and so it is the shortest one
        const double step = size * std::max(1.0, static_cast<double>(above) - total) / wrong;
        for (int city = 0; city < n; city++)
            price[city] += step * (0.7 * (degree[city] - 2) + 0.3 * (last_degree[city] - 2));
        last_degree = degree;
    }
    // The lengths are whole numbers. A little is taken off for the errors of the sums.
    return static_cast<std::int64_t>(std::ceil(best * (1 - 1e-9) - 1e-6));
}

std::optional<Reference> known_optimum(const Instance &instance) {
    // Some files have the ending in the name, as in ulysses16.tsp.
    const std::string name = instance.name.substr(0, instance.name.rfind(".tsp"));
    const auto published = published_optima().find(name);
    if (published != published_optima().end() && published->second.cities == instance.cities())
        return Reference{published->second.length, "published"};
    const auto found = instance.comment.find(by_construction);
    if (found != std::string::npos) {
        try {
            return Reference{std::stoll(instance.comment.substr(found + by_construction.size())),
                             "by construction"};
        } catch (const std::exception &) {
        }
    }
    if (instance.cities() <= 13)
        return Reference{check_tour(instance, solve_exactly(instance)), "exact"};
    return std::nullopt;
}
