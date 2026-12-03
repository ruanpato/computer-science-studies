// What the programs print: aligned tables, bytes that are safe to show, and colours that can be turned off.
#ifndef OUTPUT_H
#define OUTPUT_H

#include "entry.h"
#include <stddef.h>

typedef enum { PLAIN, RED, GREEN, YELLOW, CYAN, GREY } color_t;

// Colours are on when the output is a terminal, NO_COLOR is not set and the program did not get --no-color.
void output_start(bool allow_colors);
const char *color_on(color_t color);
const char *color_off(void);

// A key or a value as it is shown: the bytes that are not text become escapes such as \x00, and what does not
// fit in width characters, 90 at most, is cut, with the number of bytes. The result is valid until the next
// call.
const char *show_bytes(slice_t bytes, int width);

// A table of cells, printed when all of them are known because the width of a column depends on all of them.
enum { MOST_COLUMNS = 10, LONGEST_CELL = 400 };

typedef struct {
    const char *const *titles; // one for each column, and NULL after them
    unsigned to_the_left;      // bit i is on when column i is a text, and not a number
    char **cells;
    size_t count, room;
} grid_t;

void grid_add(grid_t *grid, const char *format, ...) __attribute__((format(printf, 2, 3)));
void grid_print(grid_t *grid); // and frees the cells

#endif
