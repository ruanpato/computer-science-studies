#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1165 - Prime Number --- 11/04/2016 - 15:38*/
int main(void) {
    int prime, count, divisors = 0, i;
    scanf("%d", &count);
    while (count--) {
        scanf("%d", &prime);
        for (i = 1; i <= prime; i++) {
            if (prime % i == 0)
                divisors++;
        }
        if (divisors == 2)
            printf("%d eh primo\n", prime);
        else
            printf("%d nao eh primo\n", prime);
        divisors = 0;
        i = 1;
    }
    return 0;
}