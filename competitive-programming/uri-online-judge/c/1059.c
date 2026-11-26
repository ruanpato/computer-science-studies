#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1059 - Even numbers --- 11/04/2016 --- 14:14 */
int main(void) {
    int i;
    for (i = 1; i <= 100; i++) {
        if (i % 2 == 0)
            printf("%d\n", i);
    }
    return 0;
}