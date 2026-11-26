#include <stdio.h>

int main(void) {
    int size = 0, count = 0, counter = 0, aux;
    scanf("%d", &count);
    size = count;
    while (size--) {
        counter = 1;
        aux = count - size;
        while (counter <= size) {
            printf(" ");
            counter++;
        }
        while (aux--) {
            printf("*");
        }
        printf("\n");
    }
    while (size < count) {
        counter = count - size - 2;
        aux = count - counter;
        if (counter > 0) {
            while (aux--) {
                printf(" ");
            }
            while (counter--) {
                printf("*");
            }
            printf("\n");
        }
        size++;
    }
    return 0;
}
