// The techniques and the pieces that they share. Each technique searches until the budget ends, or until it
// has nothing more to try.
#pragma once

#include "search.hpp"

#include <vector>

void random_search(Search &search);
void nearest_neighbour(Search &search);
void local_search(Search &search);
void tabu_search(Search &search);
void simulated_annealing(Search &search);
void ant_colony(Search &search);
void evolutionary_algorithm(Search &search);

// The tour that starts in a city and always goes on to the nearest one that is left, with its length. Reads
// n(n-1)/2 distances and the one of the way back, (n+1)/2 cost computations.
std::int64_t nearest_neighbour_tour(Search &search, int start, Tour &tour);

// The first tour of a local search: random, or by the nearest neighbour from a random city. Offers it.
std::int64_t first_tour(Search &search, bool nearest, Tour &tour);

// For each city, the k nearest others, from the nearest on. Reads each distance once, (n-1)/2 cost
// computations.
std::vector<std::vector<int>> nearest_cities(Search &search, int k);

// A move of 2-opt takes out the roads a-b and c-d and puts in a-c and b-d, which turns around the piece
// between them. The city after a is b, and the one after c is d; or, when backwards, the ones before.
struct Move {
    int a, b, c, d;
    bool backwards;
};

// A tour where moves can be tried and made. All the local searches use it, so they have the same
// neighbourhood.
class TwoOpt {
  public:
    TwoOpt(const Tour &tour, std::int64_t length);

    const Tour &tour() const {
        return order_;
    }
    std::int64_t length() const {
        return length_;
    }
    int next(int city) const {
        const int p = place_[city] + 1;
        return order_[p == size_ ? 0 : p];
    }
    int previous(int city) const {
        const int p = place_[city];
        return order_[(p == 0 ? size_ : p) - 1];
    }
    // The move that joins a to c. It changes nothing when c is already next to a on that side.
    Move move(int a, int c, bool backwards) const {
        if (backwards)
            return {a, previous(a), c, previous(c), true};
        return {a, next(a), c, next(c), false};
    }
    static bool changes(const Move &m) {
        return m.b != m.c && m.a != m.d && m.a != m.c;
    }
    // Makes a move, whose change of the length was computed before. Takes at most n/2 steps.
    void make(const Move &m, std::int64_t change);

  private:
    int size_;
    Tour order_;
    std::vector<int> place_;
    std::int64_t length_;

    void turn_around(int from, int to);
};

// Goes down by moves of 2-opt until none of the neighbourhood makes the tour shorter. Offers each better
// tour.
void descend(Search &search, const std::vector<std::vector<int>> &near, TwoOpt &tour);

// The child of two tours by edge recombination, which takes its roads from the parents, and by order
// crossover, which keeps a piece of the mother and the order of the father.
Tour recombine_edges(Random &random, const Tour &mother, const Tour &father);
Tour recombine_order(Random &random, const Tour &mother, const Tour &father);
