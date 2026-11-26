#include <stdio.h>
int main() {
    double b, h;
    scanf("%lf %lf", &b, &h);
    printf("Perimeter: %.2lf, Area: %.2lf\n", b + b + h + h, b * h);
    return 0;
}
