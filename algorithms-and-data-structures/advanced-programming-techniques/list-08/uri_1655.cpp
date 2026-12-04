// Dijkstra's algorithm with products: the chance of a path is the product of the chances of its streets, all
// of them at most 1, so a path never gets safer as it grows and the safest open intersection is final.
// O(n^2) for n intersections.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int size, streets;

    while (scanf("%d", &size) == 1 && size != 0) {
        scanf("%d", &streets);
        vector<vector<double>> chance(size, vector<double>(size, 0));
        while (streets--) {
            int a, b, percent;
            scanf("%d %d %d", &a, &b, &percent);
            chance[a - 1][b - 1] = chance[b - 1][a - 1] = percent / 100.0;
        }

        vector<double> safest(size, 0);
        vector<bool> done(size, false);
        safest[0] = 1;
        for (int step = 0; step < size; step++) {
            int best = -1;
            for (int i = 0; i < size; i++)
                if (!done[i] && (best == -1 || safest[i] > safest[best]))
                    best = i;
            done[best] = true;
            for (int i = 0; i < size; i++)
                safest[i] = max(safest[i], safest[best] * chance[best][i]);
        }
        printf("%.6f percent\n", 100 * safest[size - 1]);
    }
    return 0;
}
