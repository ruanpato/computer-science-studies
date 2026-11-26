#include <stdio.h>

int main(void) {
    double value, total;
    int count = 0;
    while (scanf("%lf", &value), value >= 0) {
        total += value;
        count++;
    }
    printf("Arithmetic mean: %.2lf\n", total / count);
    return 0;
}
