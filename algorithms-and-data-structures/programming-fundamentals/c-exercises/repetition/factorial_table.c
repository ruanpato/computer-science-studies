#include <stdio.h>
int main(void) {
    int count;
    long long int number, factorial, factor = 1;
    scanf("%d", &count);
    while (count--) {
        scanf("%lld", &factorial);
        number = factorial;
        factor = 1;
        while (factor < number) {
            factorial *= factor;
            factor++;
        }
        if (factorial > 4294967296 && factorial > 0) { // 2^32
            printf("---------------------------------------------------------");
            printf("\n|%lld!|Factorial exceeds the limit of long int or is negative|\n", number);
            printf("---------------------------------------------------------\n");
        } else if (factorial <= 4294967296 && factorial > 0) {
            printf("---------------------------------------------------------");
            printf("\n|%2lld|%lld|\n", number, factorial);
            printf("---------------------------------------------------------\n");
        }
    }
    return 0;
}
