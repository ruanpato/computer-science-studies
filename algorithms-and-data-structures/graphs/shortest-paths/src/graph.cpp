#include "graph.h"
#include <stdexcept>

int Graph::add_vertex(const std::string &name) {
    int number = vertex_count();
    if (!numbers_.emplace(name, number).second)
        throw std::invalid_argument("there are two vertices named " + name);
    names_.push_back(name);
    arcs_.emplace_back();
    return number;
}

int Graph::add_edge(int from, int to, Weight weight) {
    if (from < 0 || from >= vertex_count() || to < 0 || to >= vertex_count())
        throw std::invalid_argument("an edge has an end that is not a vertex of the graph");
    // The smallest number has no absolute value in 64 bits, so the size is tested before it is taken.
    if (weight > LARGEST_TOTAL_WEIGHT || weight < -LARGEST_TOTAL_WEIGHT ||
        total_weight_ > LARGEST_TOTAL_WEIGHT - (weight < 0 ? -weight : weight))
        throw std::overflow_error(
            "the weights are too large: the sum of their absolute values has to be less than "
            "2 to the power 62, so that no cost overflows");
    total_weight_ += weight < 0 ? -weight : weight;

    int number = edge_count();
    edges_.push_back({from, to, weight});
    arcs_[from].push_back({to, number, weight});
    if (!directed_ && from != to)
        arcs_[to].push_back({from, number, weight});
    return number;
}

int Graph::find_vertex(const std::string &name) const {
    auto found = numbers_.find(name);
    return found == numbers_.end() ? -1 : found->second;
}
