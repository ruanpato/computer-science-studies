// What the program prints: aligned tables, pages, trees and colours that can be turned off.
#ifndef OUTPUT_H
#define OUTPUT_H

#include "table.h"
#include <stddef.h>

typedef enum { PLAIN, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, GREY } color_t;

// Colours are on when the output is a terminal, NO_COLOR is not set and the program did not get --no-color.
void output_start(bool allow_colors);
const char *color_on(color_t color);
const char *color_off(void);

// A table of cells, kept until it is printed because the width of a column depends on all of its cells.
typedef struct {
    int column_count;
    const char *const *titles;
    const bool *to_the_right;
    char **cells;
    size_t cell_count, room;
} grid_t;

// Adds the next cell, from left to right and from top to bottom. Returns false when there is no memory.
bool grid_add(grid_t *grid, const char *cell);
bool grid_add_number(grid_t *grid, int64_t number);

// Prints the titles and the rows, and frees the cells.
void grid_print(grid_t *grid);
void grid_free(grid_t *grid);

// Writes a value as it is shown: without line breaks and other control characters, and cut after width
// characters, with its length in bytes, when width is not 0. The caller frees the result, which is NULL when
// there is no memory.
char *show_value(const value_t *value, int width);

// Says which way a statement took and which pages it read, in one line.
void print_cost(const table_t *table, const cost_t *cost, const char *what);

// Draws a page of a file of the table, with a map of its bytes.
bool draw_page(database_t *database, table_t *table, file_kind_t kind, uint32_t number, db_error_t *error);

// Draws the index level by level, with the separators of each inner page and the first keys of the leaves.
bool draw_tree(table_t *table, db_error_t *error);

#endif
