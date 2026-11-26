#include <stdio.h>
int main() {
    double value;
    scanf("%lf", &value);
    printf("R$ %.2lf\n", value + (value * 0.1));
    return 0;
}
