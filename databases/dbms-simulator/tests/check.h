// What the test programs share. CHECK counts a condition and prints the ones that fail, PASS prints the
// sentence of a test when all of its checks held, and the random numbers are the same on every machine.
#ifndef CHECK_H
#define CHECK_H

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int failures, failures_before;

#define CHECK(condition)                                                                                     \
    do {                                                                                                     \
        if (!(condition) && ++failures <= 20)                                                                \
            printf("FAILED  %s:%d: %s\n", __FILE__, __LINE__, #condition);                                   \
    } while (0)

// For what can fail with a sentence in a db_error_t called error.
#define CHECK_GOOD(call)                                                                                     \
    do {                                                                                                     \
        if (!(call) && ++failures <= 20)                                                                     \
            printf("FAILED  %s:%d: %s: %s\n", __FILE__, __LINE__, #call, error.text);                        \
    } while (0)

static void pass(const char *sentence) {
    if (failures == failures_before)
        printf("ok      %s\n", sentence);
    failures_before = failures;
}

// The generator of George Marsaglia with 64 bits of state (xorshift64*).
static uint64_t random_state = 88172645463325252u;

static inline uint64_t random_next(void) {
    random_state ^= random_state >> 12;
    random_state ^= random_state << 25;
    random_state ^= random_state >> 27;
    return random_state * 2685821657736338717u;
}

// From 0 to limit - 1.
static inline int random_below(int limit) {
    return (int)(random_next() >> 33) % limit;
}

#endif
