// The smallest unit test library that helps: CHECK() counts, and report() says how it went. A failed check
// prints its file, its line and what was expected to be true.
#ifndef CHECK_H
#define CHECK_H

#include <stdio.h>

static int checks_passed, checks_failed;

#define CHECK(condition)                                                                                     \
    do {                                                                                                     \
        if (condition) {                                                                                     \
            checks_passed++;                                                                                 \
        } else {                                                                                             \
            checks_failed++;                                                                                 \
            printf("FAILED  %s:%d: %s\n", __FILE__, __LINE__, #condition);                                   \
        }                                                                                                    \
    } while (0)

// Returns what main() should return.
static int report(const char *name) {
    printf("%s: %d checks passed, %d failed.\n", name, checks_passed, checks_failed);
    return checks_failed == 0 ? 0 : 1;
}

#endif
