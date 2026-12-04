// Subset sum: each region is worth the number of its bridges, and the question is whether some regions add up
// to k. A bitset holds the sums that can be made, and a shift adds one region to all of them.
// O(r * k / w) for r regions, k bridges and words of w bits.
#include <bitset>
#include <cstdio>
#include <vector>

using namespace std;

const int MAX_BRIDGES = 100 * 99 / 2;

int main() {
    int regions, bridges;

    while (scanf("%d %d", &regions, &bridges) == 2) {
        vector<int> degree(regions + 1, 0);
        for (int i = 0; i < bridges; i++) {
            int a, b;
            scanf("%d %d", &a, &b);
            degree[a]++;
            degree[b]++;
        }
        bitset<MAX_BRIDGES + 1> sums;
        sums[0] = true;
        for (int region = 1; region <= regions; region++)
            sums |= sums << degree[region];
        printf("%c\n", sums[bridges] ? 'S' : 'N');
    }
    return 0;
}
