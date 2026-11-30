#include "arithmetic.h"

int32_t multiply(int32_t a, int32_t b) {
    /* Unsigned arithmetic wraps modulo 2^32, as the registers do. */
    uint32_t shifted = (uint32_t)a;
    uint32_t bits = (uint32_t)b;
    uint32_t product = 0;
    while (bits != 0) {
        if (bits & 1u) {
            product += shifted;
        }
        shifted <<= 1;
        bits >>= 1;
    }
    return (int32_t)product;
}
