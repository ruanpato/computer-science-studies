// Minimum spanning tree with Kruskal's algorithm, stopped early: S satellite channels join S groups of
// outposts, so the radio only has to bring the P outposts down to S groups, and the longest link it needs is
// the last one Kruskal takes.
// O(p^2 log p) for p outposts.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numeric>
#include <vector>

using namespace std;

struct Link {
    int a, b, length; // The length is squared, at most 2 * 10 000^2
};

int find_root(vector<int> &parent, int outpost) {
    while (parent[outpost] != outpost)
        outpost = parent[outpost] = parent[parent[outpost]];
    return outpost;
}

int main() {
    int cases, channels, size;
    scanf("%d", &cases);

    while (cases--) {
        scanf("%d %d", &channels, &size);
        vector<int> x(size), y(size);
        vector<Link> links;
        for (int i = 0; i < size; i++) {
            scanf("%d %d", &x[i], &y[i]);
            for (int j = 0; j < i; j++) {
                int dx = x[i] - x[j], dy = y[i] - y[j];
                links.push_back({i, j, dx * dx + dy * dy});
            }
        }
        sort(links.begin(), links.end(), [](const Link &p, const Link &q) { return p.length < q.length; });

        vector<int> parent(size);
        iota(parent.begin(), parent.end(), 0);
        int groups = size, longest = 0;
        for (const Link &link : links) {
            if (groups <= channels)
                break;
            int a = find_root(parent, link.a), b = find_root(parent, link.b);
            if (a != b) {
                parent[a] = b;
                groups--;
                longest = link.length;
            }
        }
        printf("%.2f\n", sqrt(longest));
    }
    return 0;
}
