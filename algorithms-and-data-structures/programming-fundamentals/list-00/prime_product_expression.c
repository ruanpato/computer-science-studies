#include <stdio.h>
#include <stdlib.h>

int is_prime(long long int x);

int main() {
    long long int product = 1, i;
    for (i = 92; i <= 1478; i++)
        if (is_prime(i))
            printf("%lld*", i);
    printf("%lld\n", product);

    return 0;
}

int is_prime(long long int x) {
    long long int i, divisors;
    for (i = 1, divisors = 0; i <= x; i++)
        if (x % i == 0)
            divisors++;
    if (divisors == 2)
        return 1;
    return 0;
}
