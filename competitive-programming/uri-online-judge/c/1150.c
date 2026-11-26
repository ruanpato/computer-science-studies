#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1150 - Exceeding Z --- 11/04/2016 --- 15:10*/
int main(void) {
    int x, z, counter = 1;

    scanf("%d %d", &x, &z);

    const int x2 = x;

    while (x >= z) {
        scanf("%d", &z);
    }

    while (x < z) {
        x = x + x2 + counter;
        counter++;
    }

    printf("%d\n", counter);

    return 0;
}