#include <stdio.h>
int main() {
    double n1, n2, n3;
    scanf("%lf %lf %lf", &n1, &n2, &n3);
    printf("Arithmetic mean: %.2f\n", ((n1 + n2 + n3) / 3));
    return 0;
}
