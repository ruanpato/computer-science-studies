#include <stdio.h>
int main(void) {
    double S1 = 1, S2 = 1, total = 0;
    while (S1 < 99 && S2 < 50) {
        total += S1 / S2;
        S1 += 2;
        S2++;
    }
    printf("S = %.2lf\n", total);
    return 0;
}
