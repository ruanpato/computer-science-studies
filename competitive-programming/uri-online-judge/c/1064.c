#include <stdio.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1064 - Positives and Average --- 11/04/2016 --- 16:58*/
int main(void) {
    double a = 0, b = 0;
    int counter = 0, count = 6;
    while (count--) {
        scanf("%lf", &a);
        if (a > 0) {
            b += a;
            counter++;
        }
    }
    printf("%d valores positivos\n%.1lf\n", counter, b / counter);
    return 0;
}