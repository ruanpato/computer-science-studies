#define _POSIX_C_SOURCE 200809L // isatty() and fileno()
#include "support.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

static bool colours;

void *resize_array(void *array, size_t count, size_t element_size) {
    void *resized = realloc(array, (count > 0 ? count : 1) * element_size);
    if (resized == NULL) {
        fprintf(stderr, "error: out of memory for %zu elements of %zu bytes\n", count, element_size);
        exit(EXIT_FAILURE);
    }
    return resized;
}

bool parse_number(const char *text, int minimum, int maximum, int *number) {
    if (*text != '-' && (*text < '0' || *text > '9'))
        return false;
    char *end;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (end == text || *end != '\0' || errno != 0 || value < minimum || value > maximum)
        return false;
    *number = (int)value;
    return true;
}

void detect_colours(void) {
    const char *no_color = getenv("NO_COLOR");
    colours = isatty(fileno(stdout)) && (no_color == NULL || *no_color == '\0');
}

void turn_colours_off(void) {
    colours = false;
}

void start_colour(const char *code) {
    if (colours)
        printf("\033[%sm", code);
}

void end_colour(void) {
    if (colours)
        printf("\033[0m");
}
