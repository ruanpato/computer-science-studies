// Floyd-Warshall's algorithm twice, and dynamic programming over the uses of the boots. Once the algorithm
// goes through every place, for the time on foot; once only through villages, since a run stops at a castle,
// for the distance of a run. Then the time to each place with one more use comes from a run out of any place
// and a walk after it.
// O(n^3 + k n^2) for n places and k uses.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int FAR = 1000000;

using Matrix = vector<vector<int>>;

void go_through(Matrix &distance, int places) { // Only through the first places
    const int size = distance.size();
    for (int middle = 0; middle < places; middle++)
        for (int a = 0; a < size; a++)
            for (int b = 0; b < size; b++)
                distance[a][b] = min(distance[a][b], distance[a][middle] + distance[middle][b]);
}

int main() {
    int cases;
    scanf("%d", &cases);

    while (cases--) {
        int villages, castles, roads, reach, uses;
        scanf("%d %d %d %d %d", &villages, &castles, &roads, &reach, &uses);
        const int size = villages + castles;
        Matrix walk(size, vector<int>(size, FAR));
        for (int i = 0; i < size; i++)
            walk[i][i] = 0;
        while (roads--) {
            int x, y, length;
            scanf("%d %d %d", &x, &y, &length);
            walk[x - 1][y - 1] = walk[y - 1][x - 1] = min(walk[x - 1][y - 1], length);
        }
        Matrix run = walk;
        go_through(walk, size);
        go_through(run, villages);

        vector<int> time = walk[size - 1]; // To each place, with the uses so far
        while (uses--) {
            vector<int> landed = time, next(size, FAR);
            for (int a = 0; a < size; a++)
                for (int b = 0; b < size; b++)
                    if (run[a][b] <= reach)
                        landed[b] = min(landed[b], time[a]);
            for (int a = 0; a < size; a++)
                for (int b = 0; b < size; b++)
                    next[b] = min(next[b], landed[a] + walk[a][b]);
            time = next;
        }
        printf("%d\n", time[0]);
    }
    return 0;
}
