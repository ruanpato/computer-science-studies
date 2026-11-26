#include <stdio.h>
/*Ruan Pato --- URI Online Judge exercises(www.urionlinejudge.com)
  1145 - Logical sequence 2 --- 11/04/2016 --- 16:*/
int main(void) {
    int per_line, last, i, column = 1;
    scanf("%d %d", &per_line, &last);
    for (i = 1; i < last + 1; i++) {
        if (per_line < column) {
            column = 1;
            printf("\n%d", i);
        } else {
            printf("%d", i);
        }
        if (i != last) {
            printf(" ");
        }
        column++;
    }
    printf("\n");
    return 0;
}