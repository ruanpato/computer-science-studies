#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1078 - Multiplication table --- 11/04/2016 --- 14:22*/
int main(void) {
    int mt, i;
    scanf("%d", &mt);
    for (i = 1; i <= 10; i++) {
        printf("%d x %d = %d\n", i, mt, i * mt);
    }
    return 0;
}