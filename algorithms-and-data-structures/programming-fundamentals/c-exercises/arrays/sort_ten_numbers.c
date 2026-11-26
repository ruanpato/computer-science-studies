#include <stdio.h>
int main() {
    int values[12], i = 10, j = 0, temp = 0;
    while (i--) {
        scanf("%d", &values[i]);
    }
    for (i = 0; i < 10; i++) {
        for (j = i + 1; j < 10; j++) {
            if (values[j] > values[i]) {
                temp = values[i];
                values[i] = values[j];
                values[j] = temp;
            }
        }
    }
    for (i = 9; i >= 0; i--) {
        printf("%d\n", values[i]);
    }
    return 0;
}