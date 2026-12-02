// Random search, greedy construction, and the three searches on the neighbourhood of 2-opt: the monotone one,
// tabu search and simulated annealing.
#include "techniques.hpp"

#include <algorithm>
#include <cmath>
#include <deque>

void random_search(Search &search) {
    while (true) {
        const Tour tour = search.random.permutation(search.cities());
        search.offer(tour, search.length(tour));
    }
}

std::int64_t nearest_neighbour_tour(Search &search, int start, Tour &tour) {
    const int n = search.cities();
    tour.assign(1, start);
    std::vector<int> left;
    for (int city = 0; city < n; city++) {
        if (city != start)
            left.push_back(city);
    }
    std::int64_t length = 0;
    while (!left.empty()) {
        int best = -1, best_distance = 0;
        for (int i = 0; i < static_cast<int>(left.size()); i++) {
            const int d = search.distance(tour.back(), left[i]);
            // The smaller number wins a tie, so that the tour does not depend on the order of the list.
            if (best < 0 || d < best_distance || (d == best_distance && left[i] < left[best])) {
                best = i;
                best_distance = d;
            }
        }
        length += best_distance;
        tour.push_back(left[best]);
        left[best] = left.back();
        left.pop_back();
    }
    length += search.distance(tour.back(), start);
    search.count_candidate();
    return length;
}

void nearest_neighbour(Search &search) {
    for (const int start : search.random.permutation(search.cities())) {
        Tour tour;
        const std::int64_t length = nearest_neighbour_tour(search, start, tour);
        search.offer(tour, length);
    }
}

std::int64_t first_tour(Search &search, bool nearest, Tour &tour) {
    std::int64_t length = 0;
    if (nearest) {
        length = nearest_neighbour_tour(search, search.random.below(search.cities()), tour);
    } else {
        tour = search.random.permutation(search.cities());
        length = search.length(tour);
    }
    search.offer(tour, length);
    return length;
}

std::vector<std::vector<int>> nearest_cities(Search &search, int k) {
    const int n = search.cities();
    k = std::min(k, n - 1);
    std::vector<std::vector<std::pair<int, int>>> all(n);
    for (int a = 0; a < n; a++) {
        for (int b = a + 1; b < n; b++) {
            const int d = search.distance(a, b);
            all[a].push_back({d, b});
            all[b].push_back({d, a});
        }
    }
    std::vector<std::vector<int>> near(n);
    for (int a = 0; a < n; a++) {
        std::partial_sort(all[a].begin(), all[a].begin() + k, all[a].end());
        for (int i = 0; i < k; i++)
            near[a].push_back(all[a][i].second);
    }
    return near;
}

TwoOpt::TwoOpt(const Tour &tour, std::int64_t length)
    : size_(static_cast<int>(tour.size())), order_(tour), place_(tour.size()), length_(length) {
    for (int i = 0; i < size_; i++)
        place_[order_[i]] = i;
}

void TwoOpt::turn_around(int from, int to) {
    int steps = to - from;
    if (steps < 0)
        steps += size_;
    for (steps = (steps + 1) / 2; steps > 0; steps--) {
        std::swap(order_[from], order_[to]);
        place_[order_[from]] = from;
        place_[order_[to]] = to;
        from = from + 1 == size_ ? 0 : from + 1;
        to = to == 0 ? size_ - 1 : to - 1;
    }
}

void TwoOpt::make(const Move &m, std::int64_t change) {
    // Forwards, the tour is a b ... c d, and it becomes a c ... b d. Backwards, it is d c ... b a, and it
    // becomes d b ... c a. The other piece turned around gives the same tour, so the shorter one is.
    const int first = m.backwards ? place_[m.c] : place_[m.b];
    const int last = m.backwards ? place_[m.b] : place_[m.c];
    int inside = last - first;
    if (inside < 0)
        inside += size_;
    inside++;
    if (2 * inside <= size_)
        turn_around(first, last);
    else
        turn_around(last + 1 == size_ ? 0 : last + 1, first == 0 ? size_ - 1 : first - 1);
    length_ += change;
}

void descend(Search &search, const std::vector<std::vector<int>> &near, TwoOpt &tour) {
    std::deque<int> queue;
    std::vector<bool> waiting(search.cities(), false);
    const auto wake = [&](int city) {
        if (!waiting[city]) {
            waiting[city] = true;
            queue.push_back(city);
        }
    };
    const auto improve = [&](int a) {
        for (const bool backwards : {false, true}) {
            const int old = search.distance(a, backwards ? tour.previous(a) : tour.next(a));
            for (const int c : near[a]) {
                // A move that makes the tour shorter puts in a road that is shorter than one that it takes
                // out. Seen from the right city, that is the road from a, and the others of the list are only
                // longer.
                const int put = search.distance(a, c);
                if (put >= old)
                    break;
                const Move m = tour.move(a, c, backwards);
                const std::int64_t change = static_cast<std::int64_t>(put) + search.distance(m.b, m.d) - old -
                                            search.distance(m.c, m.d);
                search.count_candidate();
                if (change < 0) {
                    tour.make(m, change);
                    search.offer(tour.tour(), tour.length());
                    for (const int city : {m.a, m.b, m.c, m.d})
                        wake(city);
                    return true;
                }
            }
        }
        return false;
    };
    // After a move, only the ends of its roads are tried again, which is fast and misses a few moves. So the
    // cities are all tried once more, until none of them has a move.
    bool changed = true;
    while (changed) {
        changed = false;
        for (const int city : search.random.permutation(search.cities()))
            wake(city);
        while (!queue.empty()) {
            const int a = queue.front();
            queue.pop_front();
            waiting[a] = false;
            while (improve(a))
                changed = true;
        }
    }
}

void local_search(Search &search) {
    const auto near = nearest_cities(search, static_cast<int>(search.setting("neighbours")));
    while (true) {
        Tour tour;
        const std::int64_t length = first_tour(search, search.setting("start") == 1, tour);
        TwoOpt current(tour, length);
        descend(search, near, current);
    }
}

void tabu_search(Search &search) {
    const int n = search.cities();
    const int tenure = static_cast<int>(search.setting("tenure"));
    const int spread = static_cast<int>(search.setting("spread"));
    Tour start;
    const std::int64_t length = first_tour(search, search.setting("start") == 1, start);
    const auto near = nearest_cities(search, static_cast<int>(search.setting("neighbours")));
    TwoOpt current(start, length);
    // The step from which on a road may come back.
    std::vector<std::int64_t> free_from(static_cast<std::size_t>(n) * n, 0);
    const auto road = [n](int a, int b) {
        return static_cast<std::size_t>(std::min(a, b)) * n + std::max(a, b);
    };

    for (std::int64_t step = 1;; step++) {
        Move best = {}, oldest = {};
        std::int64_t best_change = 0, oldest_change = 0, oldest_step = 0;
        int ties = 0;
        bool any = false;
        for (int a = 0; a < n; a++) {
            for (const bool backwards : {false, true}) {
                const int old = search.distance(a, backwards ? current.previous(a) : current.next(a));
                for (const int c : near[a]) {
                    const Move m = current.move(a, c, backwards);
                    if (!TwoOpt::changes(m))
                        continue;
                    const std::int64_t change = static_cast<std::int64_t>(search.distance(a, c)) +
                                                search.distance(m.b, m.d) - old - search.distance(m.c, m.d);
                    search.count_candidate();
                    const std::int64_t back = std::max(free_from[road(m.a, m.c)], free_from[road(m.b, m.d)]);
                    // A forbidden move is allowed when it gives a tour better than all the others so far.
                    if (back > step && current.length() + change >= search.cost()) {
                        if (!any && (oldest_step == 0 || back < oldest_step)) {
                            oldest = m;
                            oldest_change = change;
                            oldest_step = back;
                        }
                        continue;
                    }
                    ties = any && change == best_change ? ties + 1 : 1;
                    if (!any || change < best_change ||
                        (change == best_change && search.random.below(ties) == 0)) {
                        best = m;
                        best_change = change;
                    }
                    any = true;
                }
            }
        }
        if (!any && oldest_step == 0)
            return; // a neighbourhood without moves: three cities
        if (!any) {
            best = oldest;
            best_change = oldest_change;
        }
        const std::int64_t until = step + 1 + tenure + (spread > 0 ? search.random.below(spread + 1) : 0);
        free_from[road(best.a, best.b)] = until;
        free_from[road(best.c, best.d)] = until;
        current.make(best, best_change);
        search.offer(current.tour(), current.length());
    }
}

void simulated_annealing(Search &search) {
    const int n = search.cities();
    Tour start;
    const std::int64_t length = first_tour(search, search.setting("start") == 1, start);
    const auto near = nearest_cities(search, static_cast<int>(search.setting("neighbours")));
    if (n == 3)
        return; // one tour only
    TwoOpt current(start, length);
    const double road = std::max(1.0, static_cast<double>(length) / n);
    const double hot = search.setting("hot") * road;
    const double cooling = std::log(search.setting("cold") / search.setting("hot"));
    while (true) {
        // The temperature falls by the same factor in equal parts of the budget. It is computed again every n
        // moves.
        const double temperature = hot * std::exp(cooling * search.progress());
        for (int i = 0; i < n; i++) {
            const int a = search.random.below(n);
            const int c = near[a][search.random.below(static_cast<int>(near[a].size()))];
            const Move m = current.move(a, c, search.random.below(2) == 1);
            if (!TwoOpt::changes(m)) {
                search.charge(1); // c is already next to a; with a price, the search ends even when all are
                continue;
            }
            const std::int64_t change = static_cast<std::int64_t>(search.distance(m.a, m.c)) +
                                        search.distance(m.b, m.d) - search.distance(m.a, m.b) -
                                        search.distance(m.c, m.d);
            search.count_candidate();
            if (change <= 0 || search.random.real() < std::exp(-static_cast<double>(change) / temperature)) {
                current.make(m, change);
                search.offer(current.tour(), current.length());
            }
        }
    }
}
