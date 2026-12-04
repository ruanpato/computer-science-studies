// Depth-first search for articulation points: without a station, each subtree below it that has no edge to a
// station above it becomes a component, and so does the rest of the network when the station is not the root.
// O(n + e + n log n) for n stations and e lines; the last term sorts the answer.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

struct Network {
    vector<vector<int>> lines;
    vector<int> order, low; // order of the visit, and the first station a subtree reaches with one more line
    vector<int> pigeons;    // components without each station
    int visited = 0;

    explicit Network(int stations)
        : lines(stations), order(stations, -1), low(stations), pigeons(stations, 1) {}

    void visit(int station, int parent) {
        order[station] = low[station] = visited++;
        if (parent == -1)
            pigeons[station] = 0; // Nothing is above the root

        for (int next : lines[station]) {
            if (next == parent)
                continue;
            if (order[next] != -1) {
                low[station] = min(low[station], order[next]);
                continue;
            }
            visit(next, station);
            low[station] = min(low[station], low[next]);
            if (low[next] >= order[station])
                pigeons[station]++;
        }
    }
};

int main() {
    int stations, targets, a, b;

    while (scanf("%d %d", &stations, &targets) == 2 && stations != 0) {
        Network network(stations);
        while (scanf("%d %d", &a, &b) == 2 && a != -1) {
            network.lines[a].push_back(b);
            network.lines[b].push_back(a);
        }
        network.visit(0, -1); // The network is connected

        vector<int> ranking(stations);
        for (int station = 0; station < stations; station++)
            ranking[station] = station;
        stable_sort(ranking.begin(), ranking.end(),
                    [&](int x, int y) { return network.pigeons[x] > network.pigeons[y]; });

        for (int i = 0; i < targets; i++)
            printf("%d %d\n", ranking[i], network.pigeons[ranking[i]]);
        printf("\n");
    }
    return 0;
}
