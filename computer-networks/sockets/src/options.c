#include "options.h"

#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

_Noreturn void usage_error(const char *program, const char *format, ...) {
    va_list arguments;
    va_start(arguments, format);
    fprintf(stderr, "%s: ", program);
    vfprintf(stderr, format, arguments);
    fprintf(stderr, "\nRun %s --help for the options.\n", program);
    va_end(arguments);
    exit(EXIT_USAGE);
}

int parse_number(const char *program, const char *what, const char *text, int low, int high) {
    char *end = NULL;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (errno != 0 || end == text || *end != '\0' || value < low || value > high)
        usage_error(program, "%s must be a number from %d to %d, not '%s'.", what, low, high, text);
    return (int)value;
}

bool use_colors(int fd, bool no_color_option) {
    const char *no_color = getenv("NO_COLOR");
    return !no_color_option && (no_color == NULL || no_color[0] == '\0') && isatty(fd);
}
