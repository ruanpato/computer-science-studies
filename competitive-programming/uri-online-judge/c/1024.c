#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int count, i, out_index;
    char v[1123], encoded[1123];
    scanf("%d", &count);
    getchar();
    while (count--) {
        fgets(v, 1123, stdin);
        v[strlen(v) - 1] = '\0';

        for (i = 0, out_index = strlen(v) - 1; i < (int)strlen(v); i++) {
            encoded[out_index] = isalpha(v[i]) ? v[i] + 3 : v[i];
            out_index--;
        }
        for (i = strlen(v) / 2; i < (int)strlen(v); i++)
            encoded[i] = encoded[i] - 1;

        for (i = 0; i < (int)strlen(v); i++)
            printf("%c", encoded[i]);
        printf("\n");
    }

    return 0;
}