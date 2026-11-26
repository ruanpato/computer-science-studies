#include <stdio.h>
#include <stdlib.h>
int main() {
    int A, B;
    scanf("%d %d", &A, &B);
    if (A > B) {
        printf("%d\n", A - B);
    } else {
        printf("%d\n", B - A);
    }
    return 0;
}