/* Reads a number of rows and prints Floyd's triangle: row r holds the next r counting numbers. The
 * numbers are padded to the width of the last one. */
#include <stdio.h>

#include "../io.h"

int main(void) {
    printf("Floyd's triangle. Type the number of rows (1 to 20).\n");
    int32_t rows = read_int_between(1, 20);
    int32_t last = 0;
    for (int32_t r = 1; r <= rows; r++) {
        last += r;
    }
    int width = digit_count(last);
    int32_t next = 1;
    for (int32_t r = 1; r <= rows; r++) {
        for (int32_t c = 1; c <= r; c++) {
            if (c > 1) {
                putchar(' ');
            }
            print_padded(next, width);
            next++;
        }
        putchar('\n');
    }
    return 0;
}
