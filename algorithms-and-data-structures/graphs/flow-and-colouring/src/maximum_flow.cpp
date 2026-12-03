#include "maximum_flow.h"
#include <algorithm>
#include <stdexcept>
#include <string>

namespace {

// What an edge can still carry out of one of its vertices. The residual graph is this room, and not a graph
// apart: the two directions of an edge are read from its capacity and from what it carries now.
Weight room(const Graph &graph, const std::vector<Weight> &flow, int edge, bool forwards) {
    Weight capacity = graph.edges()[edge].weight;
    if (forwards)
        return capacity - flow[edge];
    return graph.directed() ? flow[edge] : capacity + flow[edge];
}

// An edge, as seen from one of its vertices.
struct Side {
    int edge;
    int to;
    bool forwards;
};

void check(const Graph &graph, int source, int sink) {
    int vertices = graph.vertex_count();
    if (source < 0 || source >= vertices || sink < 0 || sink >= vertices)
        throw std::invalid_argument("the source and the sink have to be vertices of the graph");
    if (source == sink)
        throw std::invalid_argument("the source and the sink are both " + graph.name(source) +
                                    ", and a flow needs two different vertices");
    for (const Edge &edge : graph.edges())
        if (edge.weight < 0)
            throw std::invalid_argument("the edge from " + graph.name(edge.from) + " to " +
                                        graph.name(edge.to) + " has capacity " + std::to_string(edge.weight) +
                                        ", and a capacity is zero or more");
}

} // namespace

MaximumFlow edmonds_karp(const Graph &graph, int source, int sink, const FlowObserver &observer) {
    check(graph, source, sink);
    MaximumFlow result;
    result.flow.assign(graph.edge_count(), 0);

    // Both vertices of an edge see it, also when it is directed: the second one can send back.
    std::vector<std::vector<Side>> sides(graph.vertex_count());
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        if (edge.from == edge.to)
            continue;
        sides[edge.from].push_back({number, edge.to, true});
        sides[edge.to].push_back({number, edge.from, false});
    }

    std::vector<bool> reached;
    std::vector<int> queue, previous_vertex(graph.vertex_count());
    std::vector<Side> previous_side(graph.vertex_count());
    auto search = [&] {
        reached.assign(graph.vertex_count(), false);
        reached[source] = true;
        queue.assign(1, source);
        for (std::size_t next = 0; next < queue.size() && !reached[sink]; next++) {
            int vertex = queue[next];
            for (const Side &side : sides[vertex])
                if (!reached[side.to] && room(graph, result.flow, side.edge, side.forwards) > 0) {
                    reached[side.to] = true;
                    previous_vertex[side.to] = vertex;
                    previous_side[side.to] = side;
                    queue.push_back(side.to);
                }
        }
        return static_cast<bool>(reached[sink]);
    };

    while (search()) {
        Augmentation step{{{sink}, {}}, {}, LARGEST_TOTAL_WEIGHT, 0, result.flow};
        for (int vertex = sink; vertex != source; vertex = previous_vertex[vertex]) {
            const Side &side = previous_side[vertex];
            step.amount = std::min(step.amount, room(graph, result.flow, side.edge, side.forwards));
            step.path.vertices.push_back(previous_vertex[vertex]);
            step.path.edges.push_back(side.edge);
            step.against.push_back(graph.directed() && !side.forwards);
        }
        for (int vertex = sink; vertex != source; vertex = previous_vertex[vertex]) {
            const Side &side = previous_side[vertex];
            result.flow[side.edge] += side.forwards ? step.amount : -step.amount;
        }
        result.value += step.amount;
        result.augmentations++;
        if (observer) {
            std::reverse(step.path.vertices.begin(), step.path.vertices.end());
            std::reverse(step.path.edges.begin(), step.path.edges.end());
            std::reverse(step.against.begin(), step.against.end());
            step.value = result.value;
            observer(step);
        }
    }

    // The last search did not get to the sink, and what it reached is one side of a minimum cut.
    result.source_side = reached;
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        bool leaves = reached[edge.from] && !reached[edge.to];
        bool enters = !reached[edge.from] && reached[edge.to];
        if (leaves || (enters && !graph.directed()))
            result.cut.push_back(number);
    }
    return result;
}
