#include <stdio.h>

int main() {
    // vector[n-2] smaller value, vector[n-3] smaller value index, vector[n-1] bigger value
    int n, i, vector[103];
    printf("\nEnter the size of the vector: ");
    scanf("%d", &n);
    n += 3;
    for (i = 0; i < (n - 3); i++) {
        printf("\nEnter the element of index %d: ", i);
        scanf("%d", &vector[i]);
        if (i == 0) {
            vector[n - 3] = i;
            vector[n - 2] = vector[0];
            vector[n - 1] = vector[0];
        } else {
            if (vector[n - 2] > vector[i]) {
                vector[n - 2] = vector[i];
                vector[n - 3] = i;
            }
            if (vector[n - 1] < vector[i])
                vector[n - 1] = vector[i];
        }
    }
    printf("\nLargest value: %d\nIndex of the smallest value: %d\n", vector[n - 1], vector[n - 3]);

    return 0;
}