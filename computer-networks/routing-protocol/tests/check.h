/* What the test programs share: CHECK counts a condition and prints the ones that fail, and FINISH prints the
   sentence of a test and ends it. */
#ifndef CHECK_H
#define CHECK_H

#include <stdbool.h>
#include <stdio.h>

static int failures;
static int failures_before;

#define CHECK(condition)                                                                                     \
    do {                                                                                                     \
        if (!(condition)) {                                                                                  \
            failures++;                                                                                      \
            printf("FAILED  %s:%d: %s\n", __FILE__, __LINE__, #condition);                                   \
        }                                                                                                    \
    } while (0)

#define FINISH(sentence)                                                                                     \
    do {                                                                                                     \
        if (failures == failures_before)                                                                     \
            printf("ok  %s\n", sentence);                                                                    \
        failures_before = failures;                                                                          \
    } while (0)

#endif
