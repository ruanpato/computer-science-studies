/* Random inputs that depend only on the seed and on the place of each element, and their comparison. */
#ifndef INPUT_H
#define INPUT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Element number `index` of the sequence of a seed: SplitMix64, which can start anywhere. */
uint64_t random_word(uint64_t seed, uint64_t index);

void fill_words(uint64_t seed, size_t count, uint64_t *x); /* any 64 bits */
void fill_doubles(uint64_t seed, size_t count, double *x); /* from -1 to 1, without 1, with 53 random bits */

/* Whether two arrays have the same bits. */
bool same_words(size_t count, const uint64_t *x, const uint64_t *y);
bool same_doubles(size_t count, const double *x, const double *y);

#endif
