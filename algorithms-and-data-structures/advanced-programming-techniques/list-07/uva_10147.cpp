// Minimum spanning tree with Prim's algorithm on the complete graph of the towns, where the highways that
// exist cost nothing. The lengths are compared by their squares, which are whole numbers.
// O(n^2) for n towns, without a list of the pairs.
#include <algorithm>
#include <climits>
#include <cstdio>
#include <utility>
#include <vector>

using namespace std;

struct Town {
    int x, y;
};

int main() {
    int cases, size, existing, a, b;
    scanf("%d", &cases);

    for (int i = 0; i < cases; i++) {
        scanf("%d", &size);
        vector<Town> towns(size);
        for (Town &town : towns)
            scanf("%d %d", &town.x, &town.y);

        vector<vector<int>> length(size, vector<int>(size)); // Squared; at most 2 * 20 000^2, below INT_MAX
        for (int t = 0; t < size; t++) {
            for (int u = 0; u < size; u++) {
                int dx = towns[t].x - towns[u].x, dy = towns[t].y - towns[u].y;
                length[t][u] = dx * dx + dy * dy;
            }
        }
        scanf("%d", &existing);
        while (existing--) {
            scanf("%d %d", &a, &b);
            length[a - 1][b - 1] = length[b - 1][a - 1] = 0;
        }

        // The cheapest highway from each town to a town already in the tree
        vector<int> cheapest(size, INT_MAX), neighbour(size, -1);
        vector<bool> in_tree(size, false);
        vector<pair<int, int>> built;
        cheapest[0] = 0;
        for (int step = 0; step < size; step++) {
            int town = -1;
            for (int t = 0; t < size; t++) {
                if (!in_tree[t] && (town == -1 || cheapest[t] < cheapest[town]))
                    town = t;
            }
            in_tree[town] = true;
            if (cheapest[town] > 0)
                built.push_back({neighbour[town] + 1, town + 1});
            for (int t = 0; t < size; t++) {
                if (!in_tree[t] && length[town][t] < cheapest[t]) {
                    cheapest[t] = length[town][t];
                    neighbour[t] = town;
                }
            }
        }

        if (i > 0)
            printf("\n");
        if (built.empty())
            printf("No new highways need\n");
        for (auto [from, to] : built)
            printf("%d %d\n", from, to);
    }
    return 0;
}
