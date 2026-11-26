#include <stdio.h>

int main(void) {
    int size = 9, count = 9, counter = 0, aux, N, NI;
    scanf("%d", &count);
    size = count + 1;
    while (size--) {
        if (size > 0) {
            counter = 1;
            aux = count - size;
            N = 1;
            while (counter < size) {
                printf("  ");
                counter++;
            }
            while (aux--) {
                printf("%d ", N);
                N++;
            }
            NI = N;
            while (NI >= 1) {
                printf("%d ", NI);
                NI--;
            }
            printf("\n");
        }
    }
    while (size < count) {
        counter = count - size - 2;
        aux = count - counter;
        N = 1;
        if (counter > 0) {
            while (aux--) {
                printf("  ");
            }
            while (counter--) {
                printf("%d ", N);
                N++;
            }
            printf("\n");
        }
        size++;
    }
    return 0;
}
