#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1067 - Odd Numbers*/
int main(void) {
    int tot = 0, tot2 = 1;
    scanf("%d", &tot);
    while (tot2 <= tot) {
        if (tot2 % 2 != 0) {
            printf("%d\n", tot2);
        }
        tot2++;
    }
    return 0;
}