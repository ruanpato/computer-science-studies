#include "spanning_tree.h"
#include <algorithm>
#include <numeric>
#include <queue>
#include <stdexcept>
#include <tuple>

namespace {

void check_undirected(const Graph &graph) {
    if (graph.directed())
        throw std::invalid_argument(
            "a minimum spanning tree is of an undirected graph, and this one is directed");
}

// The sets of vertices that are already joined.
class Groups {
  public:
    explicit Groups(int vertices) : parent_(vertices) {
        std::iota(parent_.begin(), parent_.end(), 0);
    }
    // Returns false when the two were already in the same group.
    bool join(int a, int b) {
        a = find(a);
        b = find(b);
        parent_[a] = b;
        return a != b;
    }

  private:
    int find(int vertex) {
        while (parent_[vertex] != vertex) {
            parent_[vertex] = parent_[parent_[vertex]];
            vertex = parent_[vertex];
        }
        return vertex;
    }
    std::vector<int> parent_;
};

} // namespace

SpanningTree prim(const Graph &graph, int start, const TreeObserver &observer) {
    check_undirected(graph);
    // The edges that leave the tree: the lightest first, then the one to the vertex with the lowest number,
    // and then the one from the vertex with the highest number, as in minimum-spanning-tree.
    struct Candidate {
        Weight weight;
        int to;
        int from;
        int edge;
    };
    auto later = [](const Candidate &a, const Candidate &b) {
        return std::make_tuple(a.weight, a.to, -a.from, a.edge) >
               std::make_tuple(b.weight, b.to, -b.from, b.edge);
    };
    std::priority_queue<Candidate, std::vector<Candidate>, decltype(later)> candidates(later);
    std::vector<bool> in_tree(graph.vertex_count(), false);
    SpanningTree tree;

    auto add = [&](int vertex) {
        in_tree[vertex] = true;
        for (const Arc &arc : graph.arcs_from(vertex))
            if (!in_tree[arc.to])
                candidates.push({arc.weight, arc.to, vertex, arc.edge});
    };
    add(start);
    while (!candidates.empty()) {
        Candidate best = candidates.top();
        candidates.pop();
        if (in_tree[best.to]) // a lighter edge brought the vertex in since this one was found
            continue;
        tree.edges.push_back(best.edge);
        tree.cost += best.weight;
        if (observer)
            observer({best.edge, true, best.to});
        add(best.to);
    }
    return tree;
}

SpanningTree kruskal(const Graph &graph, const TreeObserver &observer) {
    check_undirected(graph);
    std::vector<int> order(graph.edge_count());
    std::iota(order.begin(), order.end(), 0);
    auto key = [&](int number) {
        const Edge &edge = graph.edges()[number];
        return std::make_tuple(edge.weight, std::min(edge.from, edge.to), std::max(edge.from, edge.to),
                               number);
    };
    std::sort(order.begin(), order.end(), [&](int a, int b) { return key(a) < key(b); });

    Groups groups(graph.vertex_count());
    SpanningTree tree;
    for (int number : order) {
        const Edge &edge = graph.edges()[number];
        bool chosen = groups.join(edge.from, edge.to);
        if (chosen) {
            tree.edges.push_back(number);
            tree.cost += edge.weight;
        }
        if (observer)
            observer({number, chosen, -1});
    }
    return tree;
}
