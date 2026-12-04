// Maximum flow with Dinic's algorithm: each square is an edge between an entrance and an exit, with a
// capacity of one for floating ice, which drowns behind the first person, and no limit for an iceberg and a
// wood. The people are the source, and each wood leads to the sink with room for P of them.
// O(E * f) for E edges and f people: each phase adds at least one person, and 30 x 30 squares give E <= 5400
// and f <= 450.
#include <algorithm>
#include <iostream>
#include <queue>
#include <string>
#include <vector>

using namespace std;

const int NO_LIMIT = 1000000;

struct Flow {
    struct Edge {
        int to, room;
    };
    vector<Edge> edges; // Edge e and its reverse e ^ 1 are neighbours
    vector<vector<int>> leaving;
    vector<int> level, next_edge;

    explicit Flow(int vertices) : leaving(vertices) {}

    void add(int from, int to, int capacity) {
        leaving[from].push_back(edges.size());
        edges.push_back({to, capacity});
        leaving[to].push_back(edges.size());
        edges.push_back({from, 0});
    }

    bool find_levels(int source, int sink) {
        level.assign(leaving.size(), -1);
        level[source] = 0;
        queue<int> pending;
        pending.push(source);
        while (!pending.empty()) {
            int vertex = pending.front();
            pending.pop();
            for (int e : leaving[vertex]) {
                if (edges[e].room > 0 && level[edges[e].to] == -1) {
                    level[edges[e].to] = level[vertex] + 1;
                    pending.push(edges[e].to);
                }
            }
        }
        return level[sink] != -1;
    }

    int push(int vertex, int sink, int amount) {
        if (vertex == sink)
            return amount;
        for (int &i = next_edge[vertex]; i < (int)leaving[vertex].size(); i++) {
            int e = leaving[vertex][i];
            if (edges[e].room == 0 || level[edges[e].to] != level[vertex] + 1)
                continue;
            int pushed = push(edges[e].to, sink, min(amount, edges[e].room));
            if (pushed > 0) {
                edges[e].room -= pushed;
                edges[e ^ 1].room += pushed;
                return pushed;
            }
        }
        return 0;
    }

    int maximum(int source, int sink) {
        int total = 0;
        while (find_levels(source, sink)) {
            next_edge.assign(leaving.size(), 0);
            while (int pushed = push(source, sink, NO_LIMIT))
                total += pushed;
        }
        return total;
    }
};

int main() {
    int rows, columns, wood_capacity;

    while (cin >> rows >> columns >> wood_capacity) {
        vector<string> area(rows);
        for (string &row : area)
            cin >> row;

        int squares = rows * columns, source = 2 * squares, sink = source + 1;
        Flow flow(2 * squares + 2);
        for (int row = 0; row < rows; row++) {
            for (int column = 0; column < columns; column++) {
                char kind = area[row][column];
                if (kind == '~')
                    continue;
                int entrance = row * columns + column, exit = entrance + squares;
                flow.add(entrance, exit, kind == '*' || kind == '.' ? 1 : NO_LIMIT);
                if (kind == '*')
                    flow.add(source, entrance, 1);
                if (kind == '#')
                    flow.add(entrance, sink, wood_capacity);

                const int steps[4][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
                for (auto [down, right] : steps) {
                    int r = row + down, c = column + right;
                    if (r >= 0 && r < rows && c >= 0 && c < columns && area[r][c] != '~')
                        flow.add(exit, r * columns + c, NO_LIMIT);
                }
            }
        }
        cout << flow.maximum(source, sink) << '\n';
    }
    return 0;
}
