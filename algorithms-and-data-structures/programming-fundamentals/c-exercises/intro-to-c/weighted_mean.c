#include <stdio.h>
int main() {
    double n1, n2, n3, n4;
    scanf("%lf %lf %lf %lf", &n1, &n2, &n3, &n4);
    printf("%.2lf", (n1 * 1 + n2 * 2 + n3 * 3 + n4 * 4) / 10);
    return 0;
}
