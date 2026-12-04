// Ad hoc: the laser starts a new piece in every layer that the position before did not need, so the answer
// adds each descent of the final shape, from left to right, with the block at its full height before it.
// O(c) for a block of length c.
#include <cstdio>

using namespace std;

int main() {
    int height, length;

    while (scanf("%d %d", &height, &length) == 2 && height != 0) {
        int previous = height, pieces = 0; // At most 10^8 pieces
        for (int i = 0; i < length; i++) {
            int x;
            scanf("%d", &x);
            if (x < previous)
                pieces += previous - x;
            previous = x;
        }
        printf("%d\n", pieces);
    }
    return 0;
}
