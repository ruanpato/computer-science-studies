#include "runs.h"
#include <algorithm>

namespace {

const std::string INFINITE = "∞";

// The drawing that an algorithm changes as it goes, and the copies of it that make the sequence.
class Recorder {
  public:
    Recorder(const Graph &graph, const std::string &title) : graph(graph) {
        if (graph.vertex_count() > LARGEST_VERTICES || graph.edge_count() > LARGEST_EDGES)
            throw TooLarge("the graph has " + std::to_string(graph.vertex_count()) + " vertices and " +
                           std::to_string(graph.edge_count()) + " edges, and a drawing is readable up to " +
                           std::to_string(LARGEST_VERTICES) + " and " + std::to_string(LARGEST_EDGES));
        sequence.title = title;
        now.vertices.assign(graph.vertex_count(), VertexStyle::unseen);
        now.edges.assign(graph.edge_count(), EdgeStyle::plain);
        now.notes.assign(graph.vertex_count(), "");
        now.heads.assign(graph.edge_count(), NO_HEAD);
    }

    void step(const std::string &caption) {
        if (sequence.steps.size() == LARGEST_STEPS)
            throw TooLarge("the run has more than " + std::to_string(LARGEST_STEPS) +
                           " steps; use a smaller graph, or leave --steps out");
        now.caption = caption;
        sequence.steps.push_back(now);
    }

    // Marks an edge that was followed to a vertex.
    void follow(int edge, int to, EdgeStyle style) {
        now.edges[edge] = style;
        now.heads[edge] = to;
    }

    // "Bakery -- Mill (8)", or with -> when the graph is directed.
    std::string edge_text(int number) const {
        const Edge &edge = graph.edges()[number];
        return graph.name(edge.from) + (graph.directed() ? " -> " : " -- ") + graph.name(edge.to) + " (" +
               std::to_string(edge.weight) + ")";
    }

    // Marks a path or a cycle as the answer.
    void select(const Path &path) {
        for (int vertex : path.vertices)
            now.vertices[vertex] = VertexStyle::selected;
        for (std::size_t i = 0; i < path.edges.size(); i++) {
            int edge = path.edges[i];
            // With a negative weight, going through an undirected edge and back is a negative cycle.
            bool twice = now.edges[edge] == EdgeStyle::selected;
            follow(edge, twice ? BOTH_HEADS : path.vertices[i + 1], EdgeStyle::selected);
        }
    }

    const Graph &graph;
    Drawing now;
    Sequence sequence;
};

std::string count(std::size_t number, const std::string &one, const std::string &many) {
    return std::to_string(number) + ' ' + (number == 1 ? one : many);
}

std::string reached_text(const Graph &graph, const SearchTree &tree) {
    return "the tree has " + std::to_string(tree.order.size()) + " of the " +
           count(graph.vertex_count(), "vertex", "vertices");
}

// "6 edges that cost 15"
std::string edges_text(const SpanningTree &tree) {
    return count(tree.edges.size(), "edge that costs ", "edges that cost ") + std::to_string(tree.cost);
}

} // namespace

Run<SearchTree> draw_breadth_first(const Graph &graph, int start) {
    Recorder recorder(graph, "Breadth-first search from " + graph.name(start));
    recorder.sequence.vertex_legend = {{VertexStyle::unseen, "not reached"},
                                       {VertexStyle::waiting, "in the queue"},
                                       {VertexStyle::current, "out of the queue now"},
                                       {VertexStyle::visited, "done"}};
    recorder.sequence.edge_legend = {{EdgeStyle::plain, "not looked at"},
                                     {EdgeStyle::tree, "in the search tree"},
                                     {EdgeStyle::rejected, "leads to a vertex already reached"}};
    std::vector<int> depth(graph.vertex_count(), 0);
    int from = start;
    SearchTree tree = breadth_first(graph, start, [&](const SearchEvent &event) {
        Drawing &now = recorder.now;
        const std::string &name = graph.name(event.vertex);
        switch (event.kind) {
        case SearchEvent::Kind::reach:
            now.vertices[event.vertex] = VertexStyle::waiting;
            if (event.edge < 0) {
                now.notes[event.vertex] = "0";
                recorder.step(name + " goes into the queue, 0 edges from the start");
                break;
            }
            depth[event.vertex] = depth[from] + 1;
            now.notes[event.vertex] = std::to_string(depth[event.vertex]);
            recorder.follow(event.edge, event.vertex, EdgeStyle::tree);
            recorder.step(graph.name(from) + " leads to " + name + ", which goes into the queue, " +
                          count(depth[event.vertex], "edge", "edges") + " from the start");
            break;
        case SearchEvent::Kind::visit:
            from = event.vertex;
            now.vertices[event.vertex] = VertexStyle::current;
            recorder.step(name + " comes out of the queue");
            break;
        case SearchEvent::Kind::skip:
            now.edges[event.edge] = EdgeStyle::rejected;
            break;
        case SearchEvent::Kind::leave:
            now.vertices[event.vertex] = VertexStyle::visited;
            break;
        }
    });
    recorder.step("The queue is empty: " + reached_text(graph, tree));
    return {tree, recorder.sequence};
}

Run<SearchTree> draw_depth_first(const Graph &graph, int start) {
    Recorder recorder(graph, "Depth-first search from " + graph.name(start));
    recorder.sequence.vertex_legend = {{VertexStyle::unseen, "not reached"},
                                       {VertexStyle::waiting, "on the stack"},
                                       {VertexStyle::current, "on top of the stack"},
                                       {VertexStyle::visited, "done"}};
    recorder.sequence.edge_legend = {{EdgeStyle::plain, "not looked at"},
                                     {EdgeStyle::tree, "in the search tree"},
                                     {EdgeStyle::rejected, "leads to a vertex already reached"}};
    std::vector<int> stack;
    int clock = 0; // the note of a vertex has when the search arrived and when it left for good
    SearchTree tree = depth_first(graph, start, [&](const SearchEvent &event) {
        Drawing &now = recorder.now;
        const std::string &name = graph.name(event.vertex);
        switch (event.kind) {
        case SearchEvent::Kind::reach:
            now.notes[event.vertex] = std::to_string(++clock) + "/";
            now.vertices[event.vertex] = VertexStyle::current;
            if (event.edge < 0) {
                recorder.step("The search starts at " + name);
            } else {
                now.vertices[stack.back()] = VertexStyle::waiting;
                recorder.follow(event.edge, event.vertex, EdgeStyle::tree);
                recorder.step(graph.name(stack.back()) + " leads to " + name + ", and the search goes there");
            }
            stack.push_back(event.vertex);
            break;
        case SearchEvent::Kind::leave:
            now.notes[event.vertex] += std::to_string(++clock);
            now.vertices[event.vertex] = VertexStyle::visited;
            stack.pop_back();
            if (!stack.empty()) {
                now.vertices[stack.back()] = VertexStyle::current;
                recorder.step(name + " leads to nothing new: back to " + graph.name(stack.back()));
            }
            break;
        case SearchEvent::Kind::skip:
            now.edges[event.edge] = EdgeStyle::rejected;
            break;
        case SearchEvent::Kind::visit: // only a breadth-first search has a queue
            break;
        }
    });
    recorder.step("The stack is empty: " + reached_text(graph, tree));
    return {tree, recorder.sequence};
}

Run<SpanningTree> draw_prim(const Graph &graph, int start) {
    Recorder recorder(graph, "Minimum spanning tree by Prim's algorithm, from " + graph.name(start));
    recorder.sequence.weights = true;
    recorder.sequence.vertex_legend = {{VertexStyle::unseen, "outside the tree"},
                                       {VertexStyle::current, "new in the tree"},
                                       {VertexStyle::visited, "in the tree"}};
    recorder.sequence.edge_legend = {{EdgeStyle::plain, "outside the tree"},
                                     {EdgeStyle::waiting, "leaves the tree: can be next"},
                                     {EdgeStyle::tree, "in the tree"},
                                     {EdgeStyle::rejected, "both ends in the tree already"}};
    std::vector<bool> in_tree(graph.vertex_count(), false);
    auto add = [&](int vertex) {
        in_tree[vertex] = true;
        recorder.now.vertices[vertex] = VertexStyle::current;
        for (int number = 0; number < graph.edge_count(); number++) {
            const Edge &edge = graph.edges()[number];
            EdgeStyle &style = recorder.now.edges[number];
            if (style != EdgeStyle::tree && (in_tree[edge.from] || in_tree[edge.to]))
                style = in_tree[edge.from] && in_tree[edge.to] ? EdgeStyle::rejected : EdgeStyle::waiting;
        }
    };
    add(start);
    recorder.step("The tree starts with " + graph.name(start));
    int newest = start;
    SpanningTree tree = prim(graph, start, [&](const TreeEvent &event) {
        recorder.now.vertices[newest] = VertexStyle::visited;
        recorder.now.edges[event.edge] = EdgeStyle::tree;
        add(event.vertex);
        newest = event.vertex;
        recorder.step("The lightest edge that leaves the tree is " + recorder.edge_text(event.edge) +
                      ", and brings " + graph.name(newest) + " in");
    });
    recorder.now.vertices[newest] = VertexStyle::visited;
    recorder.step("No edge leaves the tree any more: it has " + edges_text(tree));
    return {tree, recorder.sequence};
}

Run<SpanningTree> draw_kruskal(const Graph &graph) {
    Recorder recorder(graph, "Minimum spanning tree by Kruskal's algorithm");
    recorder.sequence.weights = true;
    recorder.sequence.vertex_legend = {{VertexStyle::unseen, "alone"},
                                       {VertexStyle::current, "end of the edge of this step"},
                                       {VertexStyle::visited, "joined to others"}};
    recorder.sequence.edge_legend = {{EdgeStyle::plain, "still to come"},
                                     {EdgeStyle::current, "taken in this step"},
                                     {EdgeStyle::tree, "taken before"},
                                     {EdgeStyle::rejected, "would close a cycle"}};
    recorder.step("Every vertex is alone, and the edges come from the lightest to the heaviest");
    std::vector<bool> joined(graph.vertex_count(), false);
    auto paint = [&] {
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
            recorder.now.vertices[vertex] = joined[vertex] ? VertexStyle::visited : VertexStyle::unseen;
    };
    int latest = -1;
    SpanningTree tree = kruskal(graph, [&](const TreeEvent &event) {
        const Edge &edge = graph.edges()[event.edge];
        paint();
        recorder.now.vertices[edge.from] = recorder.now.vertices[edge.to] = VertexStyle::current;
        if (latest >= 0)
            recorder.now.edges[latest] = EdgeStyle::tree;
        recorder.now.edges[event.edge] = event.chosen ? EdgeStyle::current : EdgeStyle::rejected;
        latest = event.chosen ? event.edge : -1;
        if (event.chosen)
            joined[edge.from] = joined[edge.to] = true;
        recorder.step(recorder.edge_text(event.edge) +
                      (event.chosen ? " joins two trees" : " would close a cycle, and stays out"));
    });
    paint();
    if (latest >= 0)
        recorder.now.edges[latest] = EdgeStyle::tree;
    std::size_t trees = graph.vertex_count() - tree.edges.size();
    recorder.step("There are no more edges to come, and there " + std::string(trees == 1 ? "is " : "are ") +
                  count(trees, "tree", "trees") + " with " + edges_text(tree));
    return {tree, recorder.sequence};
}

Run<ShortestPaths> draw_path(const Graph &graph, int start, int end, bool by_bellman_ford, bool all_steps) {
    Recorder recorder(graph, "Shortest path from " + graph.name(start) + " to " + graph.name(end) + ", by " +
                                 (by_bellman_ford ? "Bellman-Ford" : "Dijkstra"));
    Drawing &now = recorder.now;
    recorder.sequence.weights = true;
    if (all_steps) {
        recorder.sequence.vertex_legend = {
            {VertexStyle::unseen, "no path yet"},
            {VertexStyle::waiting, by_bellman_ford ? "has a path" : "its cost can go down"},
            {VertexStyle::current, "this step"}};
        if (!by_bellman_ford)
            recorder.sequence.vertex_legend.push_back({VertexStyle::visited, "its cost is final"});
        recorder.sequence.edge_legend = {{EdgeStyle::plain, "not used"},
                                         {EdgeStyle::current, "gives a lower cost now"},
                                         {EdgeStyle::tree, "last edge of the best path so far"}};
    }

    auto note = [&](int vertex, Weight cost) {
        now.notes[vertex] = cost == UNREACHABLE ? INFINITE
                            : cost == UNBOUNDED ? "-" + INFINITE
                                                : std::to_string(cost);
    };
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        note(vertex, vertex == start ? 0 : UNREACHABLE);

    std::vector<int> previous(graph.vertex_count(), -1);
    int taken = -1, relaxed = -1, round = 0;
    // What was about the step before is back to what it is between two steps.
    auto settle = [&] {
        if (relaxed >= 0) {
            now.vertices[relaxed] = VertexStyle::waiting;
            if (previous[relaxed] >= 0)
                now.edges[previous[relaxed]] = EdgeStyle::tree;
        }
        relaxed = -1;
    };
    SearchObserver observer = [&](const SearchStep &step) {
        settle();
        if (step.kind == SearchStep::Kind::take) {
            if (taken >= 0)
                now.vertices[taken] = VertexStyle::visited;
            taken = step.vertex;
            now.vertices[taken] = VertexStyle::current;
            recorder.step(graph.name(taken) + " has the lowest cost of those that are not final: " +
                          now.notes[taken] + " is final");
        } else if (step.kind == SearchStep::Kind::relax) {
            relaxed = step.vertex;
            std::string before = now.notes[relaxed];
            note(relaxed, step.costs[relaxed]);
            if (previous[relaxed] >= 0) {
                now.edges[previous[relaxed]] = EdgeStyle::plain;
                now.heads[previous[relaxed]] = NO_HEAD;
            }
            previous[relaxed] = step.edge;
            now.vertices[relaxed] = VertexStyle::current;
            recorder.follow(step.edge, relaxed, EdgeStyle::current);
            recorder.step(recorder.edge_text(step.edge) + " takes the cost of " + graph.name(relaxed) +
                          " from " + before + " to " + now.notes[relaxed]);
        } else {
            recorder.step("Round " + std::to_string(++round) + " through all the edges is over");
        }
    };
    if (all_steps) {
        now.vertices[start] = VertexStyle::waiting;
        recorder.step("The start costs 0, and nothing else has a path yet");
    } else {
        observer = nullptr;
    }
    ShortestPaths paths =
        by_bellman_ford ? bellman_ford(graph, start, observer) : dijkstra(graph, start, observer);

    // The last drawing puts the answer on top of what the steps left, or on the plain graph.
    settle();
    if (taken >= 0)
        now.vertices[taken] = VertexStyle::visited;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        note(vertex, paths.costs[vertex]);
    if (paths.costs[end] == UNREACHABLE) {
        recorder.step("No path leads to " + graph.name(end));
        return {paths, recorder.sequence};
    }
    bool unbounded = paths.costs[end] == UNBOUNDED;
    const Path answer = unbounded ? paths.negative_cycle : paths.path_to(graph, end);
    recorder.select(answer);
    recorder.sequence.vertex_legend.push_back(
        {VertexStyle::selected, unbounded ? "negative cycle" : "shortest path"});
    recorder.sequence.edge_legend.push_back(
        {EdgeStyle::selected, unbounded ? "negative cycle" : "shortest path"});
    recorder.step(unbounded ? "Each lap of the negative cycle costs " + std::to_string(answer.cost(graph)) +
                                  ", so no path to " + graph.name(end) + " is the shortest"
                            : "The shortest path has " + count(answer.edges.size(), "edge", "edges") +
                                  " and costs " + std::to_string(paths.costs[end]));
    return {paths, recorder.sequence};
}
