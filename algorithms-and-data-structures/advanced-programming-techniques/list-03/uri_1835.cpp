// Union-find: each road that joins two groups of points leaves one group less, and the groups that are left
// need one road less than their number.
// O(m log n) for m roads between n points.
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
    int cases;
    scanf("%d", &cases);

    for (int number = 1; number <= cases; number++) {
        int points, roads;
        scanf("%d %d", &points, &roads);
        vector<int> parent(points + 1);
        iota(parent.begin(), parent.end(), 0);
        int missing = points - 1;
        while (roads--) {
            int x, y;
            scanf("%d %d", &x, &y);
            x = find_root(parent, x);
            y = find_root(parent, y);
            if (x != y) {
                parent[x] = y;
                missing--;
            }
        }
        if (missing > 0)
            printf("Caso #%d: ainda falta(m) %d estrada(s)\n", number, missing);
        else
            printf("Caso #%d: a promessa foi cumprida\n", number);
    }
    return 0;
}
