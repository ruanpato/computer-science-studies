/* How the processes work out the sum of all that is to the left of each of them: a scan with one number for
   each process. The names are here without MPI, for the program that only starts the processes. */
#ifndef JOIN_H
#define JOIN_H

#include <stdint.h>

typedef enum {
    JOIN_CHAIN,    /* each one waits for its left neighbour: p - 1 messages, one after the other */
    JOIN_DOUBLING, /* distances of 1, 2, 4, ...: about log2(p) rounds of messages at the same time */
    JOIN_LIBRARY,  /* MPI_Scan */
    JOIN_COUNT
} join;

static inline const char *join_name(join how) {
    static const char *const names[JOIN_COUNT] = {"chain", "doubling", "library"};
    return names[how];
}

/* How many messages all the processes send together. What MPI_Scan sends is its own business: 0. */
static inline uint64_t join_messages(join how, int processes) {
    uint64_t messages = 0;
    if (how == JOIN_CHAIN) {
        messages = (uint64_t)(processes - 1);
    } else if (how == JOIN_DOUBLING) {
        for (int distance = 1; distance < processes; distance *= 2) {
            messages += (uint64_t)(processes - distance);
        }
    }
    return messages;
}

#endif
