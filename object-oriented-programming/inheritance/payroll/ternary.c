#include <stdio.h>

int main() {
    int average;
    scanf("%d", &average);
    average < 4 ? printf("Failed\n") : average >= 7 ? printf("Passed\n") : printf("Final\n");
    return 0;
}
