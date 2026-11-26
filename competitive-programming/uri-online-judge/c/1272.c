#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int count, i, after_space = 1;
    char v[51];
    scanf("%d", &count);
    getchar();
    while (count--) {
        fgets(v, 51, stdin);
        v[strlen(v) - 1] = '\0';
        after_space = 1;
        for (i = 0; i < (int)strlen(v); i++) {
            if (v[i] == ' ') {
                after_space = 1;
            } else if (after_space == 1 && v[i] != ' ' && isalpha(v[i])) {
                printf("%c", v[i]);
                after_space = 0;
            }
        }
        printf("\n");
    }

    return 0;
}