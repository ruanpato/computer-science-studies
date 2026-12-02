#include "seeded_random.h"

uint64_t next_random(uint64_t *state) {
    uint64_t mixed = *state += UINT64_C(0x9E3779B97F4A7C15);
    mixed = (mixed ^ (mixed >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
    mixed = (mixed ^ (mixed >> 27)) * UINT64_C(0x94D049BB133111EB);
    return mixed ^ (mixed >> 31);
}

int random_below(uint64_t *state, int limit) {
    // The values above the last full multiple of the limit would make the smallest results more likely.
    uint64_t range = (uint64_t)limit, accepted = UINT64_MAX - UINT64_MAX % range, value;
    do
        value = next_random(state);
    while (value >= accepted);
    return (int)(value % range);
}

int random_geometric(uint64_t *state, int mean) {
    int failures = 0;
    while (random_below(state, mean + 1) != 0)
        failures++;
    return failures;
}
