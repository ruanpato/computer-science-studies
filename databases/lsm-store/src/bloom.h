// A Bloom filter: an array of bits that says whether a key may be in a file. Adding a key turns on a few bits
// that its hash points to, and a key that was added finds all of them on. A key that was never added may find
// them on too, because of others, so "yes" means "perhaps", and "no" is always right.
//
// The hash functions and the order of the bits are those of probability-and-statistics/randomised-algorithms,
// where the README has the format and the analysis.
#ifndef BLOOM_H
#define BLOOM_H

#include "entry.h"
#include <stdint.h>

typedef struct {
    uint64_t bits; // 0 for no filter, which answers "perhaps" to everything; 2^32 at most
    int hashes;
    uint8_t *array; // (bits + 7) / 8 bytes
} bloom_t;

#define MOST_HASHES 64

uint64_t bloom_hash(slice_t key);

void bloom_add(bloom_t *filter, uint64_t hash);
bool bloom_may_have(const bloom_t *filter, uint64_t hash);

// The number of bits for each key with the fewest false positives.
int bloom_best_hashes(double bits_per_key);

// The share of the keys that were never added and find their bits on, by the usual formula.
double bloom_expected_mistakes(const bloom_t *filter, uint64_t keys);

#endif
