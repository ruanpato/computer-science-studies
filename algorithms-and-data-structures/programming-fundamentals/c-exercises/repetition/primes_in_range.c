#include <stdio.h>
int main(void) {
    int a = 92, divisor, limit, divisors;
    while (a < 1478) {
        for (divisor = 1, limit = a, divisors = 0; divisor < limit; divisor++) {
            if (a % divisor == 0) {
                divisors++;
            }
        }
        if (divisors == 2) {
            printf("%d\n", a);
        }
        a++;
    }
    return 0;
}
