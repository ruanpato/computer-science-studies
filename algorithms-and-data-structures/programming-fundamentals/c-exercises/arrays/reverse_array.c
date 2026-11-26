#include <stdio.h>
int main() {
    int size = 0;
    printf("Type the length of the array:\n");
    scanf("%d", &size);
    int values[size], count = 0;
    printf("Type the values\n");
    for (count = 0; count < size; count++) {
        scanf("%d", &values[count]);
    }
    while (count--) {
        printf("%d\n", values[count]);
    }
    return 0;
}