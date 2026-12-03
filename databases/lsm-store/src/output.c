#include "output.h"
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static bool colors;

void output_start(bool allow_colors) {
    const char *no_color = getenv("NO_COLOR");
    colors = allow_colors && isatty(STDOUT_FILENO) && (no_color == NULL || *no_color == '\0');
}

const char *color_on(color_t color) {
    static const char *const codes[] = {"", "\033[31m", "\033[32m", "\033[33m", "\033[36m", "\033[90m"};
    return colors ? codes[color] : "";
}

const char *color_off(void) {
    return colors ? "\033[0m" : "";
}

// In UTF-8, the bytes from 0x80 to 0xBF continue a character.
static bool continues(uint8_t byte) {
    return (byte & 0xC0) == 0x80;
}

const char *show_bytes(slice_t bytes, int width) {
    static char text[LONGEST_CELL];
    size_t used = 0;
    uint32_t i = 0;
    int shown = 0;
    for (; i < bytes.length && used < LONGEST_CELL - 40; i++) {
        uint8_t byte = bytes.bytes[i];
        bool is_control = byte < ' ' || byte == 127;
        if (!continues(byte) && shown + (is_control ? 4 : 1) > width)
            break;
        if (is_control)
            used += (size_t)snprintf(text + used, 5, "\\x%02x", byte);
        else
            text[used++] = (char)byte;
        shown += is_control ? 4 : !continues(byte);
    }
    text[used] = '\0';
    if (i < bytes.length)
        snprintf(text + used, LONGEST_CELL - used, "... (%u bytes)", bytes.length);
    return text;
}

void grid_add(grid_t *grid, const char *format, ...) {
    char text[LONGEST_CELL];
    va_list arguments;
    va_start(arguments, format);
    vsnprintf(text, sizeof text, format, arguments);
    va_end(arguments);
    if (grid->count == grid->room) {
        grid->room = 2 * grid->room + 32;
        grid->cells = realloc(grid->cells, grid->room * sizeof *grid->cells);
    }
    if (grid->cells == NULL || (grid->cells[grid->count++] = strdup(text)) == NULL) {
        fprintf(stderr, "error: there is not enough memory for the table\n");
        exit(1);
    }
}

static int width_of(const char *text) {
    int width = 0;
    for (; *text != '\0'; text++)
        width += !continues((uint8_t)*text);
    return width;
}

static void print_cell(const char *text, int width, bool to_the_left, bool last) {
    int spaces = width - width_of(text);
    if (!to_the_left)
        printf("%*s", spaces, "");
    printf("%s", text);
    if (last)
        printf("\n");
    else
        printf("%*s", (to_the_left ? spaces : 0) + 2, "");
}

// The empty cells at the end of a row have no spaces for them.
static void print_row(char *const *cells, const int *widths, unsigned to_the_left, int columns) {
    while (columns > 1 && cells[columns - 1][0] == '\0')
        columns--;
    for (int i = 0; i < columns; i++)
        print_cell(cells[i], widths[i], to_the_left >> i & 1, i == columns - 1);
}

void grid_print(grid_t *grid) {
    int widths[MOST_COLUMNS], columns = 0;
    for (; grid->titles[columns] != NULL; columns++)
        widths[columns] = width_of(grid->titles[columns]);
    for (size_t i = 0; i < grid->count; i++)
        if (width_of(grid->cells[i]) > widths[i % (size_t)columns])
            widths[i % (size_t)columns] = width_of(grid->cells[i]);
    printf("%s", color_on(CYAN));
    for (int i = 0; i < columns; i++)
        print_cell(grid->titles[i], widths[i], grid->to_the_left >> i & 1, i == columns - 1);
    printf("%s", color_off());
    for (size_t i = 0; i < grid->count; i += (size_t)columns)
        print_row(grid->cells + i, widths, grid->to_the_left, columns);
    for (size_t i = 0; i < grid->count; i++)
        free(grid->cells[i]);
    free(grid->cells);
    grid->cells = NULL;
    grid->count = grid->room = 0;
}
