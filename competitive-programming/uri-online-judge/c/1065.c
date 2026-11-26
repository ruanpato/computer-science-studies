#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1065 - Even Betweeen five Numbers --- 11/04/2016 --- 14:17*/
int main(void) {
    int i, counter = 0, count = 5;
    while (count--) {
        scanf("%d", &i);
        if (i % 2 == 0)
            counter++;
    }
    printf("%d valores pares\n", counter);
    return 0;
}