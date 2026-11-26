#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1153 - Simple factorial --- 11/04/2016 --- 15:58*/
int main(void) {
    int fator, fator2;
    scanf("%d", &fator);
    fator2 = fator;
    fator--;
    while (fator != 1) {
        fator2 = fator * fator2;
        fator--;
        printf("%d\n", fator);
    }
    printf("%d\n", fator2);
    return 0;
}