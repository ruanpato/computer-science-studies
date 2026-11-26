#include <cstdio>
#include <cstring>
#include <queue>
#include <utility>
#include <vector>

// Best paths: those tied as the best, when there is more than one best path.
// The algorithm runs Dijkstra while it finds the "best path", removing the best paths; once the "best paths"
// are removed it shows the best one, or -1 Use a matrix to

using namespace std;

typedef pair<int, int> ii;
typedef pair<int, ii> iii;

vector<ii> G[512];
int M[512][512];
vector<int> BT[512];
int D[512];

void dfs_destroy(int q, int s) {
    if (q == s)
        return;
    for (size_t i = 0; i < BT[q].size(); i++) {
        dfs_destroy(BT[q][i], s);
        M[BT[q][i]][q] = 1;
    }
}

int dijkstra(int s, int d) {
    priority_queue<iii, vector<iii>, greater<iii>> pq;

    memset(D, -1, sizeof(D));
    for (int i = 0; i < 512; i++) {
        BT[i].clear();
    }

    pq.push(iii(0, ii(s, -1)));
    while (!pq.empty()) {
        iii z = pq.top();
        pq.pop();

        int a = z.first;
        int b = z.second.first;
        int c = z.second.second;

        if (D[b] != -1 && D[b] != a)
            continue; // back to the while
        if (D[b] != -1) {
            BT[b].push_back(c);
            continue;
        }

        D[b] = a;
        BT[b].push_back(c);

        for (size_t i = 0; i < G[b].size(); i++) {
            ii y = G[b][i];

            int g = y.first;
            int h = y.second;

            if (M[b][g] == 1)
                continue;

            if (D[g] == -1) {
                pq.push(iii(D[b] + h, ii(g, b)));
            }
        }
    }

    if (D[d] == -1)
        return -1;

    dfs_destroy(d, s);

    return D[d];
}

int main() {
    int n, m;
    int s, d;
    int u, v, p;
    int res;

    while (scanf("%d %d", &n, &m), n + m) {
        scanf("%d %d", &s, &d);

        for (int i = 0; i < 512; i++) {
            G[i].clear();
        }

        for (int i = 0; i < m; i++) {
            scanf("%d %d %d", &u, &v, &p);
            G[u].push_back(ii(v, p));
        }

        memset(M, 0, sizeof(M)); // Visited edges

        res = dijkstra(s, d);
        res = dijkstra(s, d);

        printf("%d\n", res);
    }

    return 0;
}
