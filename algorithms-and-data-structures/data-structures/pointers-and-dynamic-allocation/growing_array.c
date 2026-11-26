#include <stdio.h>
#include <stdlib.h>

int main() {
    int i = 0, block_count = 1, capacity = 5, *v;
    v = (int *)malloc(sizeof(int) * 5);

    do {
        if (i == capacity) {
            block_count = 1;
            capacity += 5;
            v = (int *)realloc(v, capacity * sizeof(int));
            printf("|-------------Realloc-------------|\n");
        }
        printf("---> %d [%d]Type a different integer(0 to stop).\n->", block_count, i);
        scanf("%d", (v + i));
        i++;
        block_count++;
    } while (*(v + i - 1) != 0);

    for (capacity = 0; capacity < i - 1; capacity++)
        printf("Position[%d], Address[%p], Value[%d].\n", capacity, (void *)(v + capacity), *(v + capacity));

    free(v);
    return 0;
}