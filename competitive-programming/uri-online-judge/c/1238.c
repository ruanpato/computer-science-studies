#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int count, length, i;
    char v0[51], v1[51];
    scanf("%d", &count);
    while (count--) {
        scanf("%s %s", v0, v1);
        length = strlen(v0) + strlen(v1);
        for (i = 0; i < length; i++) {
            if (i < (int)strlen(v0))
                printf("%c", v0[i]);
            if (i < (int)strlen(v1))
                printf("%c", v1[i]);
        }
        printf("\n");
    }

    return 0;
}