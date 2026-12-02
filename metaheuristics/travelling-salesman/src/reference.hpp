// What the results of the searches are compared with: instances whose shortest tour is known, the exact
// solution of small ones, and a lower bound for the others.
#pragma once

#include "instance.hpp"

#include <optional>
#include <string>

// The instances that generate_instance makes.
//   uniform   cities anywhere in a square
//   clusters  cities around a few centres
//   circle    cities at equal distances on a circle; the shortest tour goes around it
//   grid      cities at the crossings of a grid, 100 apart; the shortest tour has length 100 n. An even
//   number of cities
// The same kind, number of cities and seed give the same instance. Throws std::invalid_argument for other
// kinds and numbers of cities.
Instance generate_instance(const std::string &kind, int cities, std::uint64_t seed);

// The most cities that solve_exactly takes: it keeps n 2^n numbers.
constexpr int max_exact_cities = 18;

// The shortest tour, by the dynamic programming of Held and Karp, in O(n² 2^n) steps.
Tour solve_exactly(const Instance &instance);

// A length that no tour can beat, by the spanning trees of Held and Karp: a tour is a path with one more city
// joined to it, and no path through the others is shorter than their smallest tree. Prices on the cities push
// the tree towards a tour and leave the order of the tours as it is, and an ascent looks for good prices.
// Each round takes O(n²) steps; with 0 there are from 1000 to 5000, the fewer the larger the instance is.
std::int64_t lower_bound(const Instance &instance, int rounds = 0);

// The length of the shortest tour when it is known, and from where.
struct Reference {
    std::int64_t length;
    std::string source; // "published", "by construction" or "exact"
};

// Looks in the optima that TSPLIB publishes, in the comment that generate_instance writes, and solves small
// instances.
std::optional<Reference> known_optimum(const Instance &instance);
