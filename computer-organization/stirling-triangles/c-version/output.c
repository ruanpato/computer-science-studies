#include "output.h"

#include <stdio.h>
#include <string.h>

#include "stirling.h"

char *format_grouped(uint64_t value, char *buffer) {
    char *next = buffer + GROUPED_SIZE - 1;
    *next = '\0';
    int in_group = 0;
    do {
        if (in_group == 3) {
            *--next = ',';
            in_group = 0;
        }
        *--next = (char)('0' + value % 10);
        in_group++;
        value /= 10;
    } while (value != 0);
    return next;
}

void print_triangle(int32_t rows) {
    char buffer[GROUPED_SIZE];
    int widths[MAX_ROWS + 1];
    for (int32_t k = 1; k <= rows; k++) {
        widths[k] = (int)strlen(format_grouped(triangle[rows][k], buffer));
    }
    for (int32_t n = 1; n <= rows; n++) {
        printf("%2d |", (int)n);
        for (int32_t k = 1; k <= n; k++) {
            printf(" %*s", widths[k], format_grouped(triangle[n][k], buffer));
        }
        putchar('\n');
    }
}
