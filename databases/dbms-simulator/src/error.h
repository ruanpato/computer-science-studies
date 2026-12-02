// How the engine says what went wrong: a function that can fail returns false and leaves one sentence in the
// db_error_t that it received.
#ifndef ERROR_H
#define ERROR_H

#include <stdbool.h>

typedef struct {
    char text[512];
} db_error_t;

// Writes the sentence and returns false, so that "return fail(error, ...)" does both.
bool fail(db_error_t *error, const char *format, ...) __attribute__((format(printf, 2, 3)));

#endif
