// Minimum spanning tree with Prim's algorithm, while uva_10369.cpp uses Kruskal's. The tree grows from one
// outpost by the closest one outside it, and no list of links is kept. The S satellite channels replace the
// S - 1 longest links of the tree, and the radio needs the longest of the others.
// O(p^2) for p outposts.
#include <algorithm>
#include <climits>
#include <cmath>
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int cases, channels, size;
    scanf("%d", &cases);

    while (cases--) {
        scanf("%d %d", &channels, &size);
        vector<int> x(size), y(size);
        for (int i = 0; i < size; i++)
            scanf("%d %d", &x[i], &y[i]);

        vector<int> distance(size, INT_MAX), links; // From the tree, squared
        vector<bool> inside(size, false);
        int last = 0;
        inside[0] = true;
        while ((int)links.size() < size - 1) {
            int closest = -1;
            for (int i = 0; i < size; i++) {
                if (inside[i])
                    continue;
                int dx = x[i] - x[last], dy = y[i] - y[last];
                distance[i] = min(distance[i], dx * dx + dy * dy);
                if (closest == -1 || distance[i] < distance[closest])
                    closest = i;
            }
            links.push_back(distance[closest]);
            inside[closest] = true;
            last = closest;
        }
        sort(links.begin(), links.end());
        printf("%.2f\n", channels >= size ? 0.0 : sqrt(links[size - 1 - max(channels, 1)]));
    }
    return 0;
}
