#include <stdio.h>
#include <stdlib.h>
int main() {
    int a;
    scanf("%d", &a);
    if (a % 2 == 0) {
        printf("Even number and ");
    } else {
        printf("Odd number and ");
    }
    if (a > 0) {
        printf("positive\n");
    } else {
        printf("negative\n");
    }
    return 0;
}