#include "colouring.h"
#include <algorithm>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>

namespace {

constexpr int NONE = -1;

// The neighbours of each vertex, each one once.
std::vector<std::vector<int>> neighbours_of(const Graph &graph) {
    std::vector<std::vector<int>> neighbours(graph.vertex_count());
    for (const Edge &edge : graph.edges()) {
        if (edge.from == edge.to)
            throw std::invalid_argument(
                "the vertex " + graph.name(edge.from) +
                " has a loop, so it can have no colour: it would be its own neighbour");
        neighbours[edge.from].push_back(edge.to);
        neighbours[edge.to].push_back(edge.from);
    }
    std::vector<int> seen_from(graph.vertex_count(), NONE);
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
        auto again = [&](int neighbour) { return std::exchange(seen_from[neighbour], vertex) == vertex; };
        std::vector<int> &list = neighbours[vertex];
        list.erase(std::remove_if(list.begin(), list.end(), again), list.end());
    }
    return neighbours;
}

// A colouring that is not complete yet, with what DSATUR has to know of each vertex.
class Painter {
  public:
    explicit Painter(const Graph &graph)
        : neighbours_(neighbours_of(graph)), colours_(graph.vertex_count(), NONE),
          seen_(graph.vertex_count()), saturation_(graph.vertex_count(), 0),
          uncoloured_(graph.vertex_count()) {
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
            uncoloured_[vertex] = static_cast<int>(neighbours_[vertex].size());
    }

    // The vertex that DSATUR takes next, or NONE when all of them have a colour.
    int most_saturated() const {
        int best = NONE;
        for (int vertex = 0; vertex < static_cast<int>(colours_.size()); vertex++)
            if (colours_[vertex] == NONE &&
                (best == NONE || saturation_[vertex] > saturation_[best] ||
                 (saturation_[vertex] == saturation_[best] && uncoloured_[vertex] > uncoloured_[best])))
                best = vertex;
        return best;
    }

    // Whether a neighbour of the vertex has the colour.
    bool is_taken(int vertex, int colour) const {
        return colour < static_cast<int>(seen_[vertex].size()) && seen_[vertex][colour] > 0;
    }

    void paint(int vertex, int colour) {
        colours_[vertex] = colour;
        for (int neighbour : neighbours_[vertex]) {
            std::vector<int> &seen = seen_[neighbour];
            if (colour >= static_cast<int>(seen.size()))
                seen.resize(colour + 1, 0);
            saturation_[neighbour] += seen[colour]++ == 0;
            uncoloured_[neighbour]--;
        }
    }

    void unpaint(int vertex) {
        int colour = colours_[vertex];
        colours_[vertex] = NONE;
        for (int neighbour : neighbours_[vertex]) {
            saturation_[neighbour] -= --seen_[neighbour][colour] == 0;
            uncoloured_[neighbour]++;
        }
    }

    // What a step would say about a vertex that has no colour yet.
    ColouringStep step(int vertex) const {
        return {vertex, saturation_[vertex], uncoloured_[vertex], colours_};
    }

    Colouring result() const {
        int last = colours_.empty() ? NONE : *std::max_element(colours_.begin(), colours_.end());
        return {colours_, last + 1};
    }

  private:
    std::vector<std::vector<int>> neighbours_;
    std::vector<int> colours_;
    std::vector<std::vector<int>> seen_; // of each vertex and colour, how many neighbours have it
    std::vector<int> saturation_;        // how many colours the neighbours have
    std::vector<int> uncoloured_;        // how many neighbours have none
};

// Colours the rest of the graph in every way that can end with fewer colours than `best`. `used` is how many
// the vertices painted so far have.
void try_the_rest(Painter &painter, int used, Colouring &best) {
    int vertex = painter.most_saturated();
    if (vertex == NONE) {
        best = painter.result();
        return;
    }
    // One colour that nobody has yet is enough to try: another new one would only swap their names.
    for (int colour = 0; colour <= used && std::max(used, colour + 1) < best.colours; colour++)
        if (!painter.is_taken(vertex, colour)) {
            painter.paint(vertex, colour);
            try_the_rest(painter, std::max(used, colour + 1), best);
            painter.unpaint(vertex);
        }
}

} // namespace

std::vector<int> graph_order(const Graph &graph) {
    std::vector<int> order(graph.vertex_count());
    std::iota(order.begin(), order.end(), 0);
    return order;
}

std::vector<int> degree_order(const Graph &graph) {
    std::vector<std::vector<int>> neighbours = neighbours_of(graph);
    std::vector<int> order = graph_order(graph);
    std::stable_sort(order.begin(), order.end(),
                     [&](int one, int other) { return neighbours[one].size() > neighbours[other].size(); });
    return order;
}

Colouring greedy_colouring(const Graph &graph, const std::vector<int> &order,
                           const ColouringObserver &observer) {
    std::vector<std::vector<int>> neighbours = neighbours_of(graph);
    std::vector<bool> in_order(graph.vertex_count(), false);
    for (int vertex : order) {
        if (vertex < 0 || vertex >= graph.vertex_count() || in_order[vertex])
            throw std::invalid_argument("the order has to have every vertex of the graph once");
        in_order[vertex] = true;
    }
    if (static_cast<int>(order.size()) != graph.vertex_count())
        throw std::invalid_argument("the order has to have every vertex of the graph once");

    Colouring result{std::vector<int>(graph.vertex_count(), NONE), 0};
    // The last vertex that could not have each colour. There is always a colour after those of the
    // neighbours.
    std::vector<int> refused_by(graph.vertex_count() + 1, NONE);
    for (int vertex : order) {
        ColouringStep step{vertex, 0, 0, result.colour};
        for (int neighbour : neighbours[vertex]) {
            int colour = result.colour[neighbour];
            if (colour == NONE)
                step.uncoloured++;
            else if (std::exchange(refused_by[colour], vertex) != vertex)
                step.saturation++;
        }
        int colour = 0;
        while (refused_by[colour] == vertex)
            colour++;
        result.colour[vertex] = colour;
        result.colours = std::max(result.colours, colour + 1);
        if (observer)
            observer(step);
    }
    return result;
}

Colouring dsatur(const Graph &graph, const ColouringObserver &observer) {
    Painter painter(graph);
    for (int vertex = painter.most_saturated(); vertex != NONE; vertex = painter.most_saturated()) {
        ColouringStep step = painter.step(vertex);
        int colour = 0;
        while (painter.is_taken(vertex, colour))
            colour++;
        painter.paint(vertex, colour);
        if (observer)
            observer(step);
    }
    return painter.result();
}

Colouring fewest_colours(const Graph &graph) {
    if (graph.vertex_count() > LARGEST_EXACT)
        throw std::invalid_argument("the graph has " + std::to_string(graph.vertex_count()) +
                                    " vertices, and the exact search stops at " +
                                    std::to_string(LARGEST_EXACT) + ", as its time can grow exponentially");
    Colouring best = dsatur(graph);
    Painter painter(graph);
    try_the_rest(painter, 0, best);
    return best;
}
