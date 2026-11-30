/* Reads two integers a and b and multiplies them by shifts and adds, printing each addition: for every
 * bit k of b that is 1, the product receives a shifted left by k bits. Products wrap modulo 2^32. */
#include <stdint.h>
#include <stdio.h>

#include "../io.h"

int main(void) {
    printf("Multiplication by shifts and adds. Type two integers, one per line.\n");
    int32_t a = read_int();
    int32_t b = read_int();
    printf("%d x %d:\n", (int)a, (int)b);
    uint32_t shifted = (uint32_t)a;
    uint32_t bits = (uint32_t)b;
    uint32_t product = 0;
    for (int k = 0; bits != 0; k++) {
        if (bits & 1u) {
            product += shifted;
            printf("  bit %d of b is 1: add a << %d = %d, total %d\n", k, k, (int)(int32_t)shifted,
                   (int)(int32_t)product);
        }
        shifted <<= 1;
        bits >>= 1;
    }
    printf("%d x %d = %d\n", (int)a, (int)b, (int)(int32_t)product);
    return 0;
}
