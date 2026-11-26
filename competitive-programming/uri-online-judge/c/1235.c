#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int count, i, j;
    char v[112], reversed[112];
    scanf("%d", &count);
    getchar();
    while (count--) {
        memset(reversed, '\0', sizeof(reversed));
        fgets(v, 112, stdin);
        v[strlen(v) - 1] = '\0';

        for (i = 0, j = strlen(v) / 2 - 1; i <= (int)strlen(v) / 2 - 1; i++) {
            reversed[i] = v[j];
            j--;
        }

        for (i = strlen(v) / 2, j = strlen(v) - 1; i < (int)strlen(v); i++) {
            reversed[i] = v[j];
            j--;
        }

        printf("%s\n", reversed);
    }

    return 0;
}