#include <stdio.h>
#include <stdlib.h>

int main() {
    int length, i;
    char *v;
    printf("Type the length of vector: ");
    scanf("%d\n", &length);
    v = (char *)malloc(sizeof(char) * length);

    for (i = 0; i < length; i++) {
        scanf("%c", (v + i));
        getchar();
    }

    for (i = 0; i < length; i++)
        printf("Position[%d], Address[%p], Value[%c].\n", i, (void *)(v + i), *(v + i));

    free(v);
    return 0;
}