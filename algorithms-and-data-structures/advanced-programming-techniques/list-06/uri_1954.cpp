// Strongly connected components and paths in a graph without cycles. A species is a strongly connected
// component, which Kosaraju's algorithm finds in an order where every arc between two of them goes forward,
// so the paths to each one are the sum of the paths to those with an arc into it. Two arcs between the same
// species count once. The searches keep their own stack, since a path can have 100 000 individuals.
// O(n + m log m) for n individuals and m arcs.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int MODULE = 1000000007;

using Graph = vector<vector<int>>;

// Appends to order the vertices that the search from start reaches and nobody reached before, each one after
// everything that was reached from it.
void search(const Graph &graph, int start, vector<bool> &reached, vector<int> &order) {
    vector<pair<int, size_t>> stack = {{start, 0}}; // A vertex and its next arc
    reached[start] = true;
    while (!stack.empty()) {
        auto &[vertex, arc] = stack.back();
        if (arc == graph[vertex].size()) {
            order.push_back(vertex);
            stack.pop_back();
            continue;
        }
        int other = graph[vertex][arc++];
        if (!reached[other]) {
            reached[other] = true;
            stack.push_back({other, 0});
        }
    }
}

int main() {
    int size, arcs, from, to;
    scanf("%d %d %d %d", &size, &arcs, &from, &to);

    Graph graph(size + 1), reversed(size + 1);
    while (arcs--) {
        int a, b;
        scanf("%d %d", &a, &b);
        graph[a].push_back(b);
        reversed[b].push_back(a);
    }

    vector<bool> reached(size + 1, false);
    vector<int> order;
    for (int vertex = 1; vertex <= size; vertex++)
        if (!reached[vertex])
            search(graph, vertex, reached, order);

    reached.assign(size + 1, false);
    vector<int> species(size + 1), members;
    int count = 0;
    for (int i = size - 1; i >= 0; i--) {
        if (reached[order[i]])
            continue;
        members.clear();
        search(reversed, order[i], reached, members);
        for (int vertex : members)
            species[vertex] = count;
        count++;
    }

    vector<pair<int, int>> between;
    for (int a = 1; a <= size; a++)
        for (int b : graph[a])
            if (species[a] != species[b])
                between.push_back({species[a], species[b]});
    sort(between.begin(), between.end());
    between.erase(unique(between.begin(), between.end()), between.end());

    vector<int> paths(count, 0);
    paths[species[from]] = 1;
    for (auto [a, b] : between) // In the order of a, so that the paths to a are complete
        paths[b] = (paths[b] + paths[a]) % MODULE;
    printf("%d\n", paths[species[to]]);
    return 0;
}
