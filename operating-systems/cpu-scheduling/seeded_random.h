// Pseudorandom numbers that depend only on the seed, so that a seed gives the same numbers on every system.
#ifndef SEEDED_RANDOM_H
#define SEEDED_RANDOM_H
#include <stdint.h>

// The next 64 bits of the SplitMix64 generator. The state starts as the seed and changes on every call.
uint64_t next_random(uint64_t *state);

// A whole number from 0 to limit - 1, each one equally likely. The limit must be positive.
int random_below(uint64_t *state, int limit);

// How many times a draw fails before it succeeds, when the mean of that count is the one given. This is the
// geometric distribution, the counterpart of the exponential one for whole numbers.
int random_geometric(uint64_t *state, int mean);

#endif
