#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int upper_next = 1, i, length;
    char v[51];
    while (fgets(v, 51, stdin) != NULL) {
        v[strlen(v) - 1] = '\0';
        length = strlen(v);
        upper_next = 1;
        for (i = 0; i < length; i++) {
            if (v[i] >= 65 && v[i] <= 90) {
                if (upper_next == 0) {
                    printf("%c", v[i] + 32);
                    upper_next = 1;
                } else {
                    printf("%c", v[i]);
                    upper_next = 0;
                }
            } else if (v[i] >= 97 && v[i] <= 122) {
                if (upper_next == 0) {
                    printf("%c", v[i]);
                    upper_next = 1;
                } else {
                    printf("%c", v[i] - 32);
                    upper_next = 0;
                }
            } else {
                printf("%c", v[i]);
            }
        }
        if (strlen(v) > 0)
            printf("\n");
        memset(v, '\0', sizeof(v));
    }

    return 0;
}