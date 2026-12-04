// Spanning tree, with union-find. The end points of the barriers form two graphs, each the dual of the other,
// and a barrier is an edge of one or of the other depending on how it is turned. The machine passes through
// every cell once when the barriers of the first graph join all of its points in a tree, with the top, the
// right and the bottom of the pond as a single point: the rest then forms a tree of the second graph, from
// the left side. So the program keeps as many barriers of the first graph as a forest can take, turns the
// others away, and turns back the ones the tree still needs. O(n^2) barriers, each with two searches of
// almost constant time.
#include <cstdio>
#include <numeric>
#include <vector>

using namespace std;

int find_root(vector<int> &parent, int point) {
    while (parent[point] != point)
        point = parent[point] = parent[parent[point]];
    return point;
}

int main() {
    int n;

    while (scanf("%d", &n) == 1) {
        // Points of the first graph: an even row from 2 to 2n - 2 and an odd column from 1 to 2n - 1. Point 0
        // is the border.
        auto point = [n](int row, int column) {
            return row == 0 || row == 2 * n || column == 2 * n + 1 ? 0 : (row / 2 - 1) * n + column / 2 + 1;
        };
        const int tree_size = n * (n - 1);
        vector<int> parent(tree_size + 1);
        iota(parent.begin(), parent.end(), 0);

        int barriers = 0, kept = 0; // Of the first graph
        vector<char> line(n + 1);
        for (int i = 1; i < 2 * n; i++) {
            scanf("%s", line.data());
            for (int j = 1; j <= n; j++) {
                int a, b;
                if (i % 2 == 1) {
                    if (line[j - 1] != 'V')
                        continue;
                    a = point(i - 1, 2 * j - 1);
                    b = point(i + 1, 2 * j - 1);
                } else {
                    if (line[j - 1] != 'H')
                        continue;
                    a = point(i, 2 * j - 1);
                    b = point(i, 2 * j + 1);
                }
                barriers++;
                a = find_root(parent, a);
                b = find_root(parent, b);
                if (a != b) {
                    parent[a] = b;
                    kept++;
                }
            }
        }
        printf("%d\n", (barriers - kept) + (tree_size - kept));
    }
    return 0;
}
