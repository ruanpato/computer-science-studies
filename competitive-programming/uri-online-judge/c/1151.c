#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1151 - Easy Fibonacci --- 11/04/2016 --- 15:17*/
int main(void) {
    int count, fi[47], i = 0;
    ;
    fi[0] = 0;
    fi[1] = 1;
    fi[2] = 1;
    scanf("%d", &count);
    while (count--) {
        if (i > 2)
            fi[i] = fi[i - 1] + fi[i - 2];
        if (count == 0)
            printf("%d\n", fi[i]);
        else
            printf("%d ", fi[i]);
        i++;
    }
    return 0;
}