#include "random_graph.h"
#include "search.h"
#include "shortest_paths.h"
#include "tests.h"
#include <algorithm>

namespace {

using Kind = SearchEvent::Kind;
using Order = std::vector<int>;

// The neighbours go by their numbers, and not by the order of the edges.
void test_order() {
    Graph graph = graph_of("undirected\nvertex a\nvertex b\nvertex c\nvertex d\nvertex e\n"
                           "edge a d\nedge a b\nedge b c\nedge c d\nedge d e\n");
    CHECK((breadth_first(graph, 0).order == Order{0, 1, 3, 2, 4}));
    CHECK((depth_first(graph, 0).order == Order{0, 1, 2, 3, 4}));
    CHECK((breadth_first(graph, 4).depth == Order{2, 3, 2, 1, 0}));
    CHECK((depth_first(graph, 0).previous_edge == Order{-1, 1, 2, 3, 4}));
}

// A directed edge goes one way only, and a vertex on its own is a whole tree.
void test_direction() {
    Graph graph = graph_of("directed\nedge a b\nedge c b\n");
    CHECK((breadth_first(graph, 0).order == Order{0, 1}));
    CHECK((depth_first(graph, 1).order == Order{1}));
    CHECK((depth_first(graph, 0).depth == Order{0, 1, -1}));
}

// A path of 200 000 edges: with a recursive search the stack of the program would not be enough.
void test_long_path() {
    constexpr int LENGTH = 200000;
    Graph graph(false);
    for (int i = 0; i <= LENGTH; i++)
        graph.add_vertex(std::to_string(i));
    for (int i = 0; i < LENGTH; i++)
        graph.add_edge(i, i + 1);
    CHECK(depth_first(graph, 0).depth[LENGTH] == LENGTH);
    CHECK(breadth_first(graph, 0).depth[LENGTH] == LENGTH);
}

// The events tell the whole story: a vertex is reached once and left once, and each edge that the search can
// follow is in the tree or is skipped, also once.
void check_events(const Graph &graph, int start, const SearchTree &tree,
                  const std::vector<SearchEvent> &events, bool with_queue) {
    Order reached, left, visited;
    std::vector<int> edges(graph.edge_count(), 0);
    for (const SearchEvent &event : events) {
        if (event.kind == Kind::reach)
            reached.push_back(event.vertex);
        if (event.kind == Kind::visit)
            visited.push_back(event.vertex);
        if (event.kind == Kind::leave)
            left.push_back(event.vertex);
        if (event.edge >= 0)
            edges[event.edge]++;
    }
    CHECK(reached == tree.order);
    CHECK(visited == (with_queue ? reached : Order{}));
    CHECK(std::is_permutation(left.begin(), left.end(), reached.begin(), reached.end()));
    CHECK(reached.front() == start);
    bool all_once = true;
    for (int number = 0; number < graph.edge_count(); number++)
        all_once = all_once && edges[number] == (tree.depth[graph.edges()[number].from] >= 0 ? 1 : 0);
    CHECK(all_once);
}

// On random graphs the two searches reach the same vertices, the breadth-first tree has the shortest paths,
// and in an undirected graph each edge outside the depth-first tree goes from a vertex to an ancestor of it.
void test_random_graphs() {
    std::mt19937_64 random(126);
    for (int round = 0; round < 300; round++) {
        bool directed = round % 2 == 0;
        int vertices = 1 + static_cast<int>(random() % 12);
        Graph graph = random_graph(random, directed, vertices, static_cast<int>(random() % 25), {1, 1});
        int start = static_cast<int>(random() % vertices);

        std::vector<SearchEvent> wide_events, deep_events;
        SearchTree wide =
            breadth_first(graph, start, [&](const SearchEvent &event) { wide_events.push_back(event); });
        SearchTree deep =
            depth_first(graph, start, [&](const SearchEvent &event) { deep_events.push_back(event); });
        check_events(graph, start, wide, wide_events, true);
        check_events(graph, start, deep, deep_events, false);

        ShortestPaths paths = dijkstra(graph, start);
        bool same_depths = true, same_reach = true, good_parents = true, to_ancestors = true;
        for (int vertex = 0; vertex < vertices; vertex++) {
            same_depths = same_depths &&
                          wide.depth[vertex] == (is_cost(paths.costs[vertex]) ? paths.costs[vertex] : -1);
            same_reach = same_reach && (wide.depth[vertex] < 0) == (deep.depth[vertex] < 0);
            for (const SearchTree *tree : {&wide, &deep}) {
                int edge = tree->previous_edge[vertex];
                good_parents =
                    good_parents && (edge < 0) == (vertex == start || tree->depth[vertex] < 0) &&
                    (edge < 0 || tree->depth[graph.other_end(edge, vertex)] + 1 == tree->depth[vertex]);
            }
        }
        for (const Edge &edge : graph.edges()) {
            if (directed || deep.depth[edge.from] < 0)
                continue;
            int low = deep.depth[edge.from] > deep.depth[edge.to] ? edge.from : edge.to;
            int high = low == edge.from ? edge.to : edge.from;
            while (deep.depth[low] > deep.depth[high])
                low = graph.other_end(deep.previous_edge[low], low);
            to_ancestors = to_ancestors && low == high;
        }
        CHECK(same_depths);
        CHECK(same_reach);
        CHECK(good_parents);
        CHECK(to_ancestors);
    }
}

} // namespace

void test_search() {
    test_order();
    test_direction();
    test_long_path();
    test_random_graphs();
}
