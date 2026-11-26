#include <stdio.h>
int main() {
    double number;
    scanf("%lf", &number);
    printf("Number: %.2lf,Predecessor: %.2lf, Successor: %.2lf\n", number, number - 1, number + 1);
    return 0;
}
