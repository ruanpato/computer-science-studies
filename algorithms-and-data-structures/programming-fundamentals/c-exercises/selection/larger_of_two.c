#include <stdio.h>
#include <stdlib.h>
int main() {
    int a, b;
    scanf("%d %d", &a, &b);
    if (a == b) {
        printf("Equal numbers\n");
    } else if (a > b) {
        printf("%d is the larger number\n", a);
    } else {
        printf("%d is the larger number\n", b);
    }
    return 0;
}