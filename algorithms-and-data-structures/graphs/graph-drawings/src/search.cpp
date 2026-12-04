#include "search.h"
#include <algorithm>
#include <queue>

namespace {

// What the two searches share: the tree, and the edges that were already looked at from one of their ends.
class Search {
  public:
    Search(const Graph &graph, const SearchEventObserver &observer)
        : graph_(graph), observer_(observer), looked_at_(graph.edge_count(), false) {
        tree.previous_edge.assign(graph.vertex_count(), -1);
        tree.depth.assign(graph.vertex_count(), -1);
    }

    std::vector<Arc> sorted_arcs(int vertex) const {
        std::vector<Arc> arcs = graph_.arcs_from(vertex);
        std::sort(arcs.begin(), arcs.end(),
                  [](const Arc &a, const Arc &b) { return a.to != b.to ? a.to < b.to : a.edge < b.edge; });
        return arcs;
    }

    void tell(SearchEvent::Kind kind, int vertex, int edge = -1) const {
        if (observer_)
            observer_({kind, vertex, edge});
    }

    void reach(int vertex, int edge, int depth) {
        tree.order.push_back(vertex);
        tree.previous_edge[vertex] = edge;
        tree.depth[vertex] = depth;
        tell(SearchEvent::Kind::reach, vertex, edge);
    }

    // Goes through an edge of a vertex, and returns whether it led to a new one.
    bool follow(int vertex, const Arc &arc) {
        if (tree.depth[arc.to] < 0) {
            looked_at_[arc.edge] = true;
            reach(arc.to, arc.edge, tree.depth[vertex] + 1);
            return true;
        }
        if (!looked_at_[arc.edge]) { // an undirected edge is in two lists, and is skipped once
            looked_at_[arc.edge] = true;
            tell(SearchEvent::Kind::skip, vertex, arc.edge);
        }
        return false;
    }

    SearchTree tree;

  private:
    const Graph &graph_;
    const SearchEventObserver &observer_;
    std::vector<bool> looked_at_;
};

} // namespace

SearchTree breadth_first(const Graph &graph, int start, const SearchEventObserver &observer) {
    Search search(graph, observer);
    std::queue<int> waiting;
    search.reach(start, -1, 0);
    waiting.push(start);
    while (!waiting.empty()) {
        int vertex = waiting.front();
        waiting.pop();
        search.tell(SearchEvent::Kind::visit, vertex);
        for (const Arc &arc : search.sorted_arcs(vertex))
            if (search.follow(vertex, arc))
                waiting.push(arc.to);
        search.tell(SearchEvent::Kind::leave, vertex);
    }
    return search.tree;
}

SearchTree depth_first(const Graph &graph, int start, const SearchEventObserver &observer) {
    struct Level {
        int vertex;
        std::vector<Arc> arcs;
        std::size_t next = 0;
    };
    Search search(graph, observer);
    std::vector<Level> stack;
    search.reach(start, -1, 0);
    stack.push_back({start, search.sorted_arcs(start)});
    while (!stack.empty()) {
        Level &level = stack.back();
        if (level.next == level.arcs.size()) {
            search.tell(SearchEvent::Kind::leave, level.vertex);
            stack.pop_back();
            continue;
        }
        const Arc arc = level.arcs[level.next++];
        if (search.follow(level.vertex, arc))
            stack.push_back({arc.to, search.sorted_arcs(arc.to)});
    }
    return search.tree;
}
