// Dynamic programming on a circle. Patches can slide clockwise until each one starts at a hole that no other
// covers, so the choice at a hole is the patch that starts there, which says what the next hole is. Opening
// the circle at each hole in turn makes it a line, and the best line is the answer.
// O(n^2) for n holes.
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

int main() {
    int holes, around;
    int length[2];

    while (scanf("%d %d %d %d", &holes, &around, &length[0], &length[1]) == 4) {
        vector<int> position(2 * holes); // The holes twice, the second time one turn later
        for (int i = 0; i < holes; i++)
            scanf("%d", &position[i]);
        sort(position.begin(), position.begin() + holes);
        for (int i = 0; i < holes; i++)
            position[holes + i] = position[i] + around;

        vector<int> next[2]; // The first hole that a patch from each hole does not cover
        for (int patch = 0; patch < 2; patch++) {
            next[patch].resize(holes);
            for (int i = 0, j = 0; i < holes; i++) {
                while (j < 2 * holes && position[j] <= position[i] + length[patch])
                    j++;
                next[patch][i] = j;
            }
        }

        int best = 2 * holes * around;
        vector<int> cost(2 * holes + 1); // Of covering from a hole to the end of the line
        for (int first = 0; first < holes; first++) {
            int end = first + holes;
            cost[end] = 0;
            for (int i = end - 1; i >= first; i--) {
                int turn = i >= holes ? holes : 0;
                int one = cost[min(end, next[0][i - turn] + turn)] + length[0];
                int other = cost[min(end, next[1][i - turn] + turn)] + length[1];
                cost[i] = min(one, other);
            }
            best = min(best, cost[first]);
        }
        printf("%d\n", best);
    }
    return 0;
}
