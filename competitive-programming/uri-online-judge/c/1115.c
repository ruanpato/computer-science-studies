#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1115 - S Sequence --- 11/04/2016 --- 16:04*/
int main(void) {

    float i, tot = 0;
    for (i = 1; i <= 100; i++) {
        tot += 1 / i;
    }
    printf("%.2f\n", tot);
    return 0;
}