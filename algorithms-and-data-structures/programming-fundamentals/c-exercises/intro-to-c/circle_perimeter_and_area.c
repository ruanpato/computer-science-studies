#include <stdio.h>
#define PI 3.14159265
int main() {
    double radius;
    scanf("%lf", &radius);
    printf("Perimeter: %.3lf, Area: %.3lf\n", (2 * PI * radius), (PI * (radius * radius)));
    return 0;
}
