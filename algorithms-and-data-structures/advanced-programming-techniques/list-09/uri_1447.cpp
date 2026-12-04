// Minimum cost flow with successive shortest paths: each round sends up to K friends along the cheapest way
// left, which may take back seats of an earlier round. The potentials keep every price at zero or more, so
// Dijkstra's algorithm finds each way.
// O(n^3) for n cities: a round is O(n^2) and fills a flight out of the first city, or is the last one.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const long long FAR = 4e18;

int main() {
    int cities, routes, instance = 0;

    while (scanf("%d %d", &cities, &routes) == 2) {
        vector<vector<long long>> price(cities, vector<long long>(cities, -1)); // -1 where there is no route
        while (routes--) {
            int a, b;
            long long cost;
            scanf("%d %d %lld", &a, &b, &cost);
            price[a - 1][b - 1] = price[b - 1][a - 1] = cost;
        }
        long long friends, seats, total = 0;
        scanf("%lld %lld", &friends, &seats);

        vector<vector<long long>> taken(cities, vector<long long>(cities, 0)); // Seats, in one direction
        vector<long long> potential(cities, 0);
        while (friends > 0) {
            vector<long long> distance(cities, FAR);
            vector<int> previous(cities, -1);
            vector<bool> done(cities, false);
            distance[0] = 0;
            for (int step = 0; step < cities; step++) {
                int a = -1;
                for (int i = 0; i < cities; i++)
                    if (!done[i] && distance[i] < FAR && (a == -1 || distance[i] < distance[a]))
                        a = i;
                if (a == -1)
                    break;
                done[a] = true;
                for (int b = 0; b < cities; b++) {
                    if (price[a][b] < 0 || taken[a][b] == seats)
                        continue;
                    long long cost = taken[b][a] > 0 ? -price[a][b] : price[a][b];
                    long long reached = distance[a] + cost + potential[a] - potential[b];
                    if (reached < distance[b]) {
                        distance[b] = reached;
                        previous[b] = a;
                    }
                }
            }
            if (distance[cities - 1] == FAR)
                break;
            for (int i = 0; i < cities; i++)
                if (distance[i] < FAR)
                    potential[i] += distance[i];

            long long group = friends;
            for (int b = cities - 1; b != 0; b = previous[b]) {
                int a = previous[b];
                group = min(group, taken[b][a] > 0 ? taken[b][a] : seats - taken[a][b]);
            }
            for (int b = cities - 1; b != 0; b = previous[b]) {
                int a = previous[b];
                (taken[b][a] > 0 ? taken[b][a] : taken[a][b]) += taken[b][a] > 0 ? -group : group;
            }
            friends -= group;
            total +=
                group * potential[cities - 1]; // The price of this way, since the first city stays at zero
        }

        printf("Instancia %d\n", ++instance);
        if (friends > 0)
            printf("impossivel\n\n");
        else
            printf("%lld\n\n", total);
    }
    return 0;
}
