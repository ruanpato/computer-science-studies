#include "input.h"

#include <string.h>

uint64_t random_word(uint64_t seed, uint64_t index) {
    uint64_t z = seed * UINT64_C(0xD1342543DE82EF95) + (index + 1) * UINT64_C(0x9E3779B97F4A7C15);
    z = (z ^ (z >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    z = (z ^ (z >> 27)) * UINT64_C(0x94D049BB133111EB);
    return z ^ (z >> 31);
}

void fill_words(uint64_t seed, size_t count, uint64_t *x) {
    for (size_t i = 0; i < count; i++) {
        x[i] = random_word(seed, i);
    }
}

void fill_doubles(uint64_t seed, size_t count, double *x) {
    for (size_t i = 0; i < count; i++) {
        x[i] = (double)(random_word(seed, i) >> 11) * 0x1.0p-52 - 1.0;
    }
}

bool same_words(size_t count, const uint64_t *x, const uint64_t *y) {
    return count == 0 || memcmp(x, y, count * sizeof *x) == 0;
}

bool same_doubles(size_t count, const double *x, const double *y) {
    return count == 0 || memcmp(x, y, count * sizeof *x) == 0;
}
