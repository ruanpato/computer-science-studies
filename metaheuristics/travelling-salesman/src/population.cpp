// The techniques that work with many tours at once: ant colony optimisation and the evolutionary algorithm.
#include "techniques.hpp"

#include <algorithm>
#include <cmath>
#include <numeric>

namespace {

// Draws an index with a chance proportional to its weight.
int wheel(Random &random, const std::vector<double> &weights, int count) {
    const double total = std::accumulate(weights.begin(), weights.begin() + count, 0.0);
    double point = random.real() * total;
    for (int i = 0; i + 1 < count; i++) {
        point -= weights[i];
        if (point < 0)
            return i;
    }
    return count - 1;
}

} // namespace

void ant_colony(Search &search) {
    const int n = search.cities();
    const int ants = static_cast<int>(search.setting("ants"));
    const double alpha = search.setting("alpha"), beta = search.setting("beta"), rho = search.setting("rho");
    const auto at = [n](int a, int b) { return static_cast<std::size_t>(a) * n + b; };

    Tour best;
    std::int64_t best_length = nearest_neighbour_tour(search, search.random.below(n), best);
    search.offer(best, best_length);
    const auto near = nearest_cities(search, static_cast<int>(search.setting("neighbours")));

    // How good each road looks by its length alone. Reading one of these numbers is reading a distance.
    std::vector<double> nearness(static_cast<std::size_t>(n) * n, 0);
    for (int a = 0; a < n; a++) {
        for (int b = a + 1; b < n; b++)
            nearness[at(a, b)] = nearness[at(b, a)] =
                std::pow(1.0 / std::max(0.5, 1.0 * search.distance(a, b)), beta);
    }
    // The pheromone stays between two limits, which follow the best tour. The lower one keeps every road
    // possible.
    double most = 1.0 / (rho * static_cast<double>(std::max<std::int64_t>(best_length, 1)));
    double least = most / (2.0 * n);
    std::vector<double> pheromone(static_cast<std::size_t>(n) * n, most);
    std::vector<double> weight(static_cast<std::size_t>(n) * n, 0);

    std::vector<double> weights(n);
    std::vector<int> options(n);
    for (std::int64_t iteration = 1;; iteration++) {
        for (std::size_t i = 0; i < weight.size(); i++)
            weight[i] = (alpha == 1 ? pheromone[i] : std::pow(pheromone[i], alpha)) * nearness[i];
        Tour iteration_best;
        std::int64_t iteration_length = 0;
        for (int ant = 0; ant < ants; ant++) {
            Tour tour(1, search.random.below(n));
            std::vector<bool> visited(n, false);
            visited[tour[0]] = true;
            while (static_cast<int>(tour.size()) < n) {
                const int a = tour.back();
                int count = 0;
                for (const int b : near[a]) {
                    if (!visited[b]) {
                        options[count] = b;
                        weights[count++] = weight[at(a, b)];
                    }
                }
                const bool listed = count > 0;
                if (!listed) {
                    for (int b = 0; b < n; b++) {
                        if (!visited[b]) {
                            options[count] = b;
                            weights[count++] = weight[at(a, b)];
                        }
                    }
                }
                search.charge(count);
                // Far from the cities of its list, an ant goes to the best of the others.
                const int i =
                    listed ? wheel(search.random, weights, count)
                           : static_cast<int>(std::max_element(weights.begin(), weights.begin() + count) -
                                              weights.begin());
                tour.push_back(options[i]);
                visited[options[i]] = true;
            }
            const std::int64_t length = search.length(tour);
            search.offer(tour, length);
            if (iteration_best.empty() || length < iteration_length) {
                iteration_best = tour;
                iteration_length = length;
            }
        }
        if (iteration_length < best_length) {
            best = iteration_best;
            best_length = iteration_length;
            most = 1.0 / (rho * static_cast<double>(std::max<std::int64_t>(best_length, 1)));
            least = most / (2.0 * n);
        }
        for (double &p : pheromone)
            p = std::max(least, p * (1 - rho));
        // Most of the time the best tour of the iteration leaves pheromone, and every fifth time the best of
        // all.
        const bool all_time = iteration % 5 == 0;
        const Tour &trail = all_time ? best : iteration_best;
        const double amount =
            1.0 / static_cast<double>(std::max<std::int64_t>(all_time ? best_length : iteration_length, 1));
        for (int i = 0; i < n; i++) {
            const int a = trail[i], b = trail[(i + 1) % n];
            pheromone[at(a, b)] = pheromone[at(b, a)] = std::min(most, pheromone[at(a, b)] + amount);
        }
    }
}

// Edge recombination: the child goes from city to city along the roads of its parents, and takes first the
// city that has the fewest of them left. When a city has none, the child jumps to a random one.
Tour recombine_edges(Random &random, const Tour &mother, const Tour &father) {
    const int n = static_cast<int>(mother.size());
    std::vector<std::vector<int>> roads(n);
    for (const Tour *parent : {&mother, &father}) {
        for (int i = 0; i < n; i++) {
            const int a = (*parent)[i], b = (*parent)[(i + 1) % n];
            if (std::find(roads[a].begin(), roads[a].end(), b) == roads[a].end()) {
                roads[a].push_back(b);
                roads[b].push_back(a);
            }
        }
    }
    std::vector<int> left(n), place(n);
    std::iota(left.begin(), left.end(), 0);
    std::iota(place.begin(), place.end(), 0);
    Tour child;
    int city = mother[0];
    while (true) {
        child.push_back(city);
        left[place[city]] = left.back();
        place[left.back()] = place[city];
        left.pop_back();
        for (const int b : roads[city])
            roads[b].erase(std::find(roads[b].begin(), roads[b].end(), city));
        if (left.empty())
            return child;
        int next = -1, ties = 0;
        for (const int b : roads[city]) {
            if (next < 0 || roads[b].size() < roads[next].size()) {
                next = b;
                ties = 1;
            } else if (roads[b].size() == roads[next].size() && random.below(++ties) == 0) {
                next = b;
            }
        }
        city = next >= 0 ? next : left[random.below(static_cast<int>(left.size()))];
    }
}

// Order crossover: the child keeps a piece of the mother in its place, and the other cities come in the order
// in which the father visits them, from the end of the piece on.
Tour recombine_order(Random &random, const Tour &mother, const Tour &father) {
    const int n = static_cast<int>(mother.size());
    const int first = random.below(n), size = 1 + random.below(n - 1);
    Tour child(n);
    std::vector<bool> taken(n, false);
    for (int i = 0; i < size; i++) {
        child[(first + i) % n] = mother[(first + i) % n];
        taken[mother[(first + i) % n]] = true;
    }
    int to = (first + size) % n;
    for (int i = 0; i < n; i++) {
        const int city = father[(first + size + i) % n];
        if (!taken[city]) {
            child[to] = city;
            to = (to + 1) % n;
        }
    }
    return child;
}

void evolutionary_algorithm(Search &search) {
    const int n = search.cities();
    const int population = static_cast<int>(search.setting("population"));
    const int tournament = static_cast<int>(search.setting("tournament"));
    const double mutation = search.setting("mutation"), polish = search.setting("polish");
    const bool by_order = search.setting("operator") == 1;
    std::vector<std::vector<int>> near;
    if (polish > 0)
        near = nearest_cities(search, static_cast<int>(search.setting("neighbours")));

    struct Individual {
        Tour tour;
        std::int64_t length;
    };
    const auto born = [&](Tour tour) {
        Individual child = {tour, search.length(tour)};
        search.offer(child.tour, child.length);
        if (polish > 0 && search.random.real() < polish) {
            TwoOpt better(child.tour, child.length);
            descend(search, near, better);
            child = {better.tour(), better.length()};
        }
        return child;
    };
    std::vector<Individual> alive;
    while (static_cast<int>(alive.size()) < population)
        alive.push_back(born(search.random.permutation(n)));
    const auto parent = [&]() -> const Individual & {
        int best = search.random.below(population);
        for (int i = 1; i < tournament; i++) {
            const int other = search.random.below(population);
            if (alive[other].length < alive[best].length)
                best = other;
        }
        return alive[best];
    };
    while (true) {
        const Tour &mother = parent().tour;
        const Tour &father = parent().tour;
        Tour tour = by_order ? recombine_order(search.random, mother, father)
                             : recombine_edges(search.random, mother, father);
        if (search.random.real() < mutation) {
            int i = search.random.below(n), j = search.random.below(n);
            if (i > j)
                std::swap(i, j);
            std::reverse(tour.begin() + i, tour.begin() + j + 1);
        }
        const Individual child = born(tour);
        // The child takes the place of the worst one, unless there is already one as long as it: two tours of
        // the same length are almost always the same tour.
        int worst = 0;
        bool repeated = false;
        for (int i = 0; i < population; i++) {
            repeated = repeated || alive[i].length == child.length;
            if (alive[i].length > alive[worst].length)
                worst = i;
        }
        if (!repeated && child.length < alive[worst].length)
            alive[worst] = child;
    }
}
