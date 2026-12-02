// The exact solution, the lower bound and the generated instances.
#include "check.hpp"
#include "reference.hpp"
#include "support.hpp"

#include <algorithm>

TEST("the exact solution is the shortest of all the orders of the cities, also when the distances are no "
     "map") {
    for (int seed = 1; seed <= 40; seed++) {
        const int n = 3 + seed % 6;
        const Instance instance = seed % 2 == 0 ? random_matrix(n, seed) : random_points(n, seed);
        Tour tour(n);
        for (int i = 0; i < n; i++)
            tour[i] = i;
        std::int64_t best = check_tour(instance, tour);
        while (std::next_permutation(tour.begin() + 1, tour.end()))
            best = std::min(best, check_tour(instance, tour));
        const std::int64_t found = check_tour(instance, solve_exactly(instance));
        CHECK(found == best) << "seed" << seed << found << best;
    }
    CHECK(contains(message_of([] { solve_exactly(random_points(19, 1)); }), "up to 18 cities"));
}

TEST("no tour is shorter than the lower bound, which is at most 5% below the shortest one on these maps") {
    for (int seed = 1; seed <= 40; seed++) {
        const int n = 4 + seed % 9;
        const Instance map = random_points(n, seed);
        const std::int64_t shortest = check_tour(map, solve_exactly(map)), bound = lower_bound(map);
        CHECK(bound <= shortest && bound >= 0.95 * shortest) << "seed" << seed << bound << shortest;
        const Instance matrix = random_matrix(n, seed);
        const std::int64_t other = check_tour(matrix, solve_exactly(matrix));
        CHECK(lower_bound(matrix) <= other) << "seed" << seed << lower_bound(matrix) << other;
    }
}

TEST("the shortest tours of the circle and of the grid are as long as their comments say: the bound agrees") {
    for (const std::string kind : {"circle", "grid"}) {
        for (const int n : {4, 6, 8, 10, 14, 36, 64, 100}) {
            const Instance instance = generate_instance(kind, n, n);
            const auto optimum = known_optimum(instance);
            CHECK(optimum && optimum->source == "by construction") << kind << n;
            CHECK(lower_bound(instance) == optimum->length)
                << kind << n << lower_bound(instance) << optimum->length;
            if (n <= 14) {
                CHECK(check_tour(instance, solve_exactly(instance)) == optimum->length) << kind << n;
            }
        }
    }
}

TEST("the same kind, size and seed give the same instance, and other sizes and kinds are refused") {
    for (const std::string kind : {"uniform", "clusters", "circle", "grid"}) {
        const std::string text = format_instance(generate_instance(kind, 24, 7));
        CHECK(text == format_instance(generate_instance(kind, 24, 7))) << kind;
        CHECK(text != format_instance(generate_instance(kind, 24, 8))) << kind;
        CHECK(text == format_instance(parse_instance(text))) << kind;
    }
    CHECK(contains(message_of([] { generate_instance("grid", 25, 1); }), "an even number"));
    CHECK(contains(message_of([] { generate_instance("uniform", 3, 1); }), "from 4 to 5000 cities"));
    CHECK(contains(message_of([] { generate_instance("spiral", 30, 1); }),
                   "there are uniform, clusters, circle and grid"));
}

TEST("the shortest tour is known by name and size, by the comment, by the exact solution, or not at all") {
    Instance named = random_points(52, 1);
    CHECK(!known_optimum(named));
    named.name = "berlin52";
    CHECK(known_optimum(named)->length == 7542 && known_optimum(named)->source == "published");
    named.name = "berlin52.tsp";
    CHECK(known_optimum(named)->length == 7542) << "some files of TSPLIB have the ending in the name";
    Instance small = random_points(8, 1);
    small.name = "berlin52";
    CHECK(known_optimum(small)->source == "exact") << "eight cities are not berlin52";
}
