#include <iostream>
#include <stdio.h>
#include <string.h>

using namespace std;
// GCD by Euclid
int gcd(int a, int b);

int main() {
    int n, m, i, j, points[11234][31], round_sum[31];
    while (true) {
        memset(round_sum, 0, sizeof(round_sum));
        scanf("%d %d", &n, &m);
        if (n == 0 && m == 0)
            break;

        for (i = 0; i < n; i++) {
            for (j = 0; j < m; j++) {
                scanf("%d", &points[i][j]);
                round_sum[j] += points[i][j];
            }
        }

        for (i = 0, j = m - 1; i < n; i++) {
            if (round_sum[j] == 0) {
                i = -1;
                j--; // Makes i 0 in the next iteration/Moves the sum back one position
            } else {
                m = gcd(points[i][j], round_sum[j]);
                printf("%d / %d\n", points[i][j] / m, round_sum[j] / m);
            }
        }
    }
    return 0;
}

int gcd(int a, int b) {
    if (b == 0)
        return a;
    return gcd(b, a % b);
}