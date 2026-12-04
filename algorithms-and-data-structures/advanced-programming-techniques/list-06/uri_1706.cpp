// Parity in each connected part, with union-find. A bridge changes two towers of one part, so the number of
// towers on B in a part is always odd or always even; when it is even, the bridges of a path between two of
// them turn both to A.
// O(n + m log n) for n towers and m bridges.
#include <cstdio>
#include <numeric>
#include <vector>

using namespace std;

int find_root(vector<int> &parent, int tower) {
    while (parent[tower] != tower)
        tower = parent[tower] = parent[parent[tower]];
    return tower;
}

int main() {
    int towers, bridges;

    while (scanf("%d %d", &towers, &bridges) == 2) {
        vector<int> parent(towers + 1), odd(towers + 1, 0);
        iota(parent.begin(), parent.end(), 0);
        for (int i = 1; i <= towers; i++) {
            char sound;
            scanf(" %c", &sound);
            odd[i] = sound == 'B';
        }
        while (bridges--) {
            int a, b;
            scanf("%d %d", &a, &b);
            a = find_root(parent, a);
            b = find_root(parent, b);
            if (a != b) {
                parent[a] = b;
                odd[b] ^= odd[a];
            }
        }
        bool possible = true;
        for (int i = 1; i <= towers; i++)
            if (parent[i] == i && odd[i])
                possible = false;
        printf("%c\n", possible ? 'Y' : 'N');
    }
    return 0;
}
