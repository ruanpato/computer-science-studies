/* What the test programs share: a check that counts, and prints the place of the first failures. */
#ifndef CHECK_H
#define CHECK_H

#include <stdio.h>

static int checks_done, checks_failed;

/* CHECK(condition, "format", ...): the text says with which values it failed. */
#define CHECK(condition, ...)                                                                                \
    do {                                                                                                     \
        checks_done++;                                                                                       \
        if (!(condition) && checks_failed++ < 10) {                                                          \
            fprintf(stderr, "%s:%d: %s: ", __FILE__, __LINE__, #condition);                                  \
            fprintf(stderr, __VA_ARGS__);                                                                    \
            fputc('\n', stderr);                                                                             \
        }                                                                                                    \
    } while (0)

#endif
