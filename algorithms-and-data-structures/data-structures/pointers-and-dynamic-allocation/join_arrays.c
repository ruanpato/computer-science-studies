#include <stdio.h>
#include <stdlib.h>

int *array_union(int *v1, int n1, int *v2, int n2);

int main() {
    int *v1, n1 = 0, *v2 = 0, n2 = 0, capacity = 4, *v3;
    v1 = (int *)malloc(capacity * sizeof(int));
    do {
        if (n1 == capacity) {
            capacity += 4;
            v1 = (int *)realloc(v1, capacity * sizeof(int));
        }
        printf("--->Type value %d of v1(0 to stop typing values for v1).\n->", n1 + 1);
        scanf("%d", (v1 + n1));
        n1++;
    } while (*(v1 + n1 - 1) != 0);
    capacity = 6;
    v2 = (int *)malloc(capacity * sizeof(int));
    do {
        if (n2 == capacity) {
            capacity += 6;
            v2 = (int *)realloc(v2, capacity * sizeof(int));
        }
        printf("--->Type value %d of v2(0 to stop typing values for v2).\n->", n2 + 1);
        scanf("%d", (v2 + n2));
        n2++;
    } while (*(v2 + n2 - 1) != 0);
    n1--;
    n2--;

    v3 = array_union(v1, n1, v2, n2);

    for (capacity = 0; capacity < (n1 + n2); capacity++)
        printf("v3[%d] = %d\n", capacity, *(v3 + capacity));

    free(v1);
    free(v2);
    free(v3);

    return 0;
}

int *array_union(int *v1, int n1, int *v2, int n2) {
    int n3 = n1 + n2, *v3, i;
    v3 = (int *)malloc(n3 * sizeof(int));
    for (i = 0; i != n1; i++) {
        *(v3 + i) = *(v1 + i);
    }
    for (i = 0; i != n2; i++) {
        *(v3 + n1 + i) = *(v2 + i);
    }

    return v3;
}