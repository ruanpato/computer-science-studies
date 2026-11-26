#include <stdio.h>
int main() {
    int count = 0, a[112], b[112], c[1123] = {0}, i = 0;
    scanf("%d", &count);
    for (i = 0; i < count; i++) {
        scanf("%d", &a[i]);
    }
    for (i = 0; i < count; i++) {
        scanf("%d", &b[i]);
        if (a[i] + b[i] >= 10) {
            c[i + 1] = a[i] + b[i] - 10;
            c[i] += 1;
        } else {
            c[i + 1] = a[i] + b[i];
        }
    }
    for (i = 0; i < count + 1; i++) {
        printf("%d ", c[i]);
    }
    printf("\n");
    return 0;
}