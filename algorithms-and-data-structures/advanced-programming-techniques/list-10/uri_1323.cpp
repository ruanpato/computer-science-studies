// Sum of squares: a grid of n x n has (n - k + 1)^2 squares of side k, so the answer is 1^2 + 2^2 + ... +
// n^2, which is n (n + 1) (2n + 1) / 6. O(1).
#include <cstdio>

int main() {
    int n;

    while (scanf("%d", &n) == 1 && n != 0)
        printf("%d\n", n * (n + 1) * (2 * n + 1) / 6);
    return 0;
}
