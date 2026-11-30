/* Reads n and prints its times table from 1 to 10, with the columns aligned. */
#include <stdio.h>

#include "../arithmetic.h"
#include "../io.h"

int main(void) {
    printf("Times table. Type a number (-999 to 999).\n");
    int32_t n = read_int_between(-999, 999);
    int width = digit_count(multiply(n, 10));
    for (int32_t i = 1; i <= 10; i++) {
        printf("%d x ", (int)n);
        print_padded(i, 2);
        printf(" = ");
        print_padded(multiply(n, i), width);
        putchar('\n');
    }
    return 0;
}
