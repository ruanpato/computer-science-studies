#include "random_graph.h"
#include "runs.h"
#include "tests.h"
#include <algorithm>

namespace {

// The edges that have a style in a drawing.
std::vector<int> edges_with(const Drawing &drawing, EdgeStyle style) {
    std::vector<int> edges;
    for (std::size_t number = 0; number < drawing.edges.size(); number++)
        if (drawing.edges[number] == style)
            edges.push_back(static_cast<int>(number));
    return edges;
}

std::vector<int> vertices_with(const Drawing &drawing, VertexStyle style) {
    std::vector<int> vertices;
    for (std::size_t vertex = 0; vertex < drawing.vertices.size(); vertex++)
        if (drawing.vertices[vertex] == style)
            vertices.push_back(static_cast<int>(vertex));
    return vertices;
}

std::vector<int> sorted(std::vector<int> numbers) {
    std::sort(numbers.begin(), numbers.end());
    return numbers;
}

// Every style that a drawing uses is in the legend of its sequence, and each drawing is of the whole graph.
void check_sequence(const Graph &graph, const Sequence &sequence, bool with_plain_ones) {
    bool explained = true, whole = !sequence.steps.empty();
    for (const Drawing &step : sequence.steps) {
        whole = whole && step.vertices.size() == static_cast<std::size_t>(graph.vertex_count()) &&
                step.notes.size() == step.vertices.size() &&
                step.edges.size() == static_cast<std::size_t>(graph.edge_count()) &&
                step.heads.size() == step.edges.size() && !step.caption.empty();
        for (VertexStyle style : step.vertices)
            explained =
                explained && ((!with_plain_ones && style == VertexStyle::unseen) ||
                              std::any_of(sequence.vertex_legend.begin(), sequence.vertex_legend.end(),
                                          [&](const auto &entry) { return entry.first == style; }));
        for (EdgeStyle style : step.edges)
            explained = explained && ((!with_plain_ones && style == EdgeStyle::plain) ||
                                      std::any_of(sequence.edge_legend.begin(), sequence.edge_legend.end(),
                                                  [&](const auto &entry) { return entry.first == style; }));
    }
    CHECK(explained);
    CHECK(whole);
}

// The tree only grows: an edge of the tree in one drawing is in the tree of the next ones.
void check_growth(const Sequence &sequence) {
    bool grows = true;
    for (std::size_t step = 1; step < sequence.steps.size(); step++)
        for (int edge : edges_with(sequence.steps[step - 1], EdgeStyle::tree))
            grows = grows && sequence.steps[step].edges[edge] == EdgeStyle::tree;
    CHECK(grows);
}

// Each step is about a limited number of vertices, and the last one, with the whole answer, is about none.
void check_current(const Sequence &sequence, std::size_t fewest, std::size_t most) {
    bool right = true;
    for (std::size_t step = 0; step < sequence.steps.size(); step++) {
        std::size_t current = vertices_with(sequence.steps[step], VertexStyle::current).size();
        bool last = step + 1 == sequence.steps.size();
        right = right && (last ? current == 0 : current >= fewest && current <= most);
    }
    CHECK(right);
}

void check_search(const Graph &graph, const Run<SearchTree> &run, const SearchTree &expected) {
    const Drawing &last = run.sequence.steps.back();
    std::vector<int> tree;
    for (int edge : expected.previous_edge)
        if (edge >= 0)
            tree.push_back(edge);
    CHECK(run.result.order == expected.order);
    CHECK(edges_with(last, EdgeStyle::tree) == sorted(tree));
    CHECK(vertices_with(last, VertexStyle::visited) == sorted(expected.order));
    bool heads = true;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        if (expected.previous_edge[vertex] >= 0)
            heads = heads && last.heads[expected.previous_edge[vertex]] == vertex;
    CHECK(heads);
    check_growth(run.sequence);
    check_sequence(graph, run.sequence, true);
}

// A drawing for each step: each vertex goes into the queue and comes out of it, or onto the stack and off it.
void test_searches(const Graph &graph, int start) {
    SearchTree wide = breadth_first(graph, start), deep = depth_first(graph, start);
    Run<SearchTree> wide_run = draw_breadth_first(graph, start), deep_run = draw_depth_first(graph, start);
    check_search(graph, wide_run, wide);
    check_search(graph, deep_run, deep);
    check_current(wide_run.sequence, 0, 1);
    check_current(deep_run.sequence, 1, 1);
    CHECK(wide_run.sequence.steps.size() == 2 * wide.order.size() + 1);
    CHECK(deep_run.sequence.steps.size() == 2 * deep.order.size());
    for (int vertex : wide.order)
        CHECK(wide_run.sequence.steps.back().notes[vertex] == std::to_string(wide.depth[vertex]));
}

void test_trees(const Graph &graph, int start) {
    SpanningTree by_prim = prim(graph, start), by_kruskal = kruskal(graph);
    Run<SpanningTree> prim_run = draw_prim(graph, start), kruskal_run = draw_kruskal(graph);
    CHECK(edges_with(prim_run.sequence.steps.back(), EdgeStyle::tree) == sorted(by_prim.edges));
    CHECK(edges_with(kruskal_run.sequence.steps.back(), EdgeStyle::tree) == sorted(by_kruskal.edges));
    CHECK(prim_run.sequence.steps.size() == by_prim.edges.size() + 2);
    CHECK(kruskal_run.sequence.steps.size() == static_cast<std::size_t>(graph.edge_count()) + 2);
    check_current(prim_run.sequence, 1, 1);
    check_current(kruskal_run.sequence, 0, 2); // the first drawing has no edge, and a loop has one end
    check_growth(prim_run.sequence);
    check_growth(kruskal_run.sequence);
    check_sequence(graph, prim_run.sequence, true);
    check_sequence(graph, kruskal_run.sequence, true);
    // The edges that Prim's algorithm can take next are those with one end in the tree.
    bool right = true;
    for (const Drawing &step : prim_run.sequence.steps)
        for (int number = 0; number < graph.edge_count(); number++) {
            const Edge &edge = graph.edges()[number];
            bool one_end = (step.vertices[edge.from] == VertexStyle::unseen) !=
                           (step.vertices[edge.to] == VertexStyle::unseen);
            right = right && one_end == (step.edges[number] == EdgeStyle::waiting);
        }
    CHECK(right);
}

void test_path(const Graph &graph, int start, int end, bool by_bellman_ford) {
    ShortestPaths paths = by_bellman_ford ? bellman_ford(graph, start) : dijkstra(graph, start);
    Path answer = paths.costs[end] == UNBOUNDED ? paths.negative_cycle : paths.path_to(graph, end);
    bool there_and_back = answer.edges.size() == 2 && answer.edges[0] == answer.edges[1];
    std::vector<int> answer_edges = sorted(answer.edges);
    if (there_and_back)
        answer_edges.pop_back();
    for (bool all_steps : {false, true}) {
        Run<ShortestPaths> run = draw_path(graph, start, end, by_bellman_ford, all_steps);
        const Drawing &last = run.sequence.steps.back();
        CHECK(run.result.costs == paths.costs);
        CHECK(edges_with(last, EdgeStyle::selected) == answer_edges);
        std::vector<int> vertices = sorted(answer.vertices);
        vertices.erase(std::unique(vertices.begin(), vertices.end()), vertices.end());
        CHECK(vertices_with(last, VertexStyle::selected) == vertices);
        bool heads = true, only_last = true, costs = true;
        for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
            costs = costs && last.notes[vertex] == (paths.costs[vertex] == UNREACHABLE ? "∞"
                                                    : paths.costs[vertex] == UNBOUNDED
                                                        ? "-∞"
                                                        : std::to_string(paths.costs[vertex]));
        CHECK(costs);
        for (std::size_t i = 0; i < answer.edges.size(); i++)
            heads = heads &&
                    last.heads[answer.edges[i]] == (there_and_back ? BOTH_HEADS : answer.vertices[i + 1]);
        for (std::size_t step = 0; step + 1 < run.sequence.steps.size(); step++)
            only_last = only_last && edges_with(run.sequence.steps[step], EdgeStyle::selected).empty();
        CHECK(heads);
        CHECK(only_last);
        CHECK(all_steps || run.sequence.steps.size() == 1);
        check_current(run.sequence, 0, 2); // the vertex taken by Dijkstra's algorithm, and a neighbour
        check_sequence(graph, run.sequence, all_steps);
        if (!all_steps || paths.costs[end] == UNBOUNDED)
            continue;
        // Under the answer are the last edges of the shortest paths to all the other vertices.
        std::vector<int> previous;
        for (int edge : paths.previous_edge)
            if (edge >= 0)
                previous.push_back(edge);
        std::vector<int> drawn = edges_with(last, EdgeStyle::tree),
                         chosen = edges_with(last, EdgeStyle::selected);
        drawn.insert(drawn.end(), chosen.begin(), chosen.end());
        if (paths.negative_cycle.empty())
            CHECK(sorted(drawn) == sorted(previous));
    }
}

// On random graphs the drawings agree with what the algorithms return.
void test_random_graphs() {
    std::mt19937_64 random(1959);
    for (int round = 0; round < 200; round++) {
        bool directed = round % 2 == 0;
        int vertices = 1 + static_cast<int>(random() % 9), edges = static_cast<int>(random() % 20);
        int start = static_cast<int>(random() % vertices), end = static_cast<int>(random() % vertices);
        Graph graph = random_graph(random, directed, vertices, edges, {0, 9});
        test_searches(graph, start);
        if (!directed)
            test_trees(graph, start);
        test_path(graph, start, end, false);
        test_path(graph, start, end, true);
        test_path(random_graph(random, directed, vertices, edges, {-2, 9}), start, end, true);
    }
}

// A graph or a run that does not fit a readable drawing is refused, and the largest one that fits is not.
void test_limits() {
    Graph line(false);
    for (int i = 0; i < LARGEST_VERTICES; i++)
        line.add_vertex(std::to_string(i));
    for (int i = 0; i < LARGEST_EDGES; i++)
        line.add_edge(i % LARGEST_VERTICES, (i + 1) % LARGEST_VERTICES);
    CHECK(draw_kruskal(line).sequence.steps.size() == static_cast<std::size_t>(LARGEST_EDGES) + 2);
    Graph more_edges = line, more_vertices(false);
    more_edges.add_edge(0, 1);
    for (int i = 0; i <= LARGEST_VERTICES; i++)
        more_vertices.add_vertex(std::to_string(i));
    CHECK(throws<TooLarge>([&] { draw_kruskal(more_edges); }));
    CHECK(throws<TooLarge>([&] { draw_breadth_first(more_vertices, 0); }));

    // Against the order of the edges, Bellman-Ford needs a round for each vertex, and here they all go down
    // each time.
    Graph slow(true);
    for (int i = 0; i < 60; i++)
        slow.add_vertex(std::to_string(i));
    for (int i = 58; i >= 0; i--)
        slow.add_edge(i, i + 1, 0);
    for (int i = 2; i < 60; i++)
        slow.add_edge(0, i, 10 * i);
    CHECK(throws<TooLarge>([&] { draw_path(slow, 0, 59, true, true); }));
    CHECK(draw_path(slow, 0, 59, true, false).sequence.steps.size() == 1);
}

} // namespace

void test_runs() {
    test_random_graphs();
    test_limits();
}
