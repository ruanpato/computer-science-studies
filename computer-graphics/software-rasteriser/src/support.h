// Errors with a text, lists that grow, and files read line by line.
#ifndef SUPPORT_H
#define SUPPORT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>

typedef struct {
    char text[512];
} error;

// Writes the text of an error and returns false, so that a function can end with `return fail(...)`.
__attribute__((format(printf, 2, 3))) bool fail(error *problem, const char *format, ...);

// The items with room for one more, which has zeros. `count` is the number of items that there are now. It
// stops the program when there is no memory.
void *with_room(void *items, int count, size_t item_size);

// Zeros for `count` items, or the end of the program when there is no memory.
void *allocate(size_t count, size_t item_size);

// A text file, one line at a time, cut into words at the spaces. What comes after a # at the start of a line,
// or after a # between spaces, is a comment. A line of nothing but comments and spaces is passed over.
enum { LINE_LENGTH = 4096, MAX_WORDS = 512 };

typedef struct {
    FILE *file;
    const char *path;
    int number;
    char text[LINE_LENGTH];
    char *words[MAX_WORDS];
    int count;
} lines;

bool open_lines(lines *in, const char *path, error *problem);

// 1 for a line, 0 at the end of the file, and -1 for a line or a file that cannot be read.
int next_line(lines *in, error *problem);

void close_lines(lines *in);

// An error in the line that was read last: "path, line 12: ...".
__attribute__((format(printf, 3, 4))) bool fail_line(const lines *in, error *problem, const char *format,
                                                     ...);

// The whole word as a number between -1e9 and 1e9, or as an integer between the limits.
bool read_number(const char *word, double *value);
bool read_integer(const char *word, int least, int most, int *value);

// The path of `name` when it is written in the file `from`: relative to its folder. False when it is too
// long.
bool path_beside(const char *from, const char *name, char *path, size_t size);

#endif
