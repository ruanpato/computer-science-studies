// A small pseudorandom generator (xorshift, 32 bits) for the tests and the measurements: the same seed gives
// the same numbers on every system, which rand() does not promise.
#ifndef RANDOM_H
#define RANDOM_H

#include <stdint.h>

typedef struct {
    uint32_t state; // never 0
} random_t;

static inline uint32_t random_next(random_t *random) {
    random->state ^= random->state << 13;
    random->state ^= random->state >> 17;
    random->state ^= random->state << 5;
    return random->state;
}

// A number from 0 to limit - 1.
static inline int random_below(random_t *random, int limit) {
    return (int)(random_next(random) % (uint32_t)limit);
}

#endif
