#include "console.h"
#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static bool colors = false;

bool console_start(int argc, char **argv) {
    const char *no_color = getenv("NO_COLOR"), *term = getenv("TERM");
    colors = isatty(STDOUT_FILENO) && (no_color == NULL || *no_color == '\0') &&
             (term == NULL || strcmp(term, "dumb") != 0);
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--no-color") != 0) {
            fprintf(stderr,
                    "%s: unknown option %s. The only option is --no-color; type the commands after "
                    "it starts, and help lists them.\n",
                    argv[0], argv[i]);
            return false;
        }
        colors = false;
    }
    return true;
}

const char *color_on(color_t color) {
    static const char *const sequences[] = {"",           "\033[1;31m", "\033[1;32m",
                                            "\033[1;33m", "\033[1;36m", "\033[90m"};
    return colors ? sequences[color] : "";
}

const char *color_off(void) {
    return colors ? "\033[0m" : "";
}

bool read_command(char *line, size_t size) {
    for (;;) {
        printf("%s>%s ", color_on(CYAN), color_off());
        fflush(stdout);
        if (fgets(line, (int)size, stdin) == NULL) {
            printf("\n");
            return false;
        }
        size_t length = strcspn(line, "\r\n");
        bool whole = line[length] != '\0' || feof(stdin);
        line[length] = '\0';
        if (!isatty(STDIN_FILENO))
            printf("%s\n", line);
        if (whole)
            return true;
        for (int c = getchar(); c != '\n' && c != EOF; c = getchar())
            ;
        printf("That line is too long: a command has at most %zu characters.\n", size - 2);
    }
}

char *next_word(char **text) {
    char *word = *text + strspn(*text, " \t");
    char *end = word + strcspn(word, " \t");
    *text = end + strspn(end, " \t");
    *end = '\0';
    return word;
}

bool parse_int(const char *word, int *number) {
    char *end;
    if (!isdigit((unsigned char)word[0]) && !(word[0] == '-' && isdigit((unsigned char)word[1])))
        return false;
    errno = 0;
    long value = strtol(word, &end, 10);
    if (*end != '\0' || errno != 0 || value < INT_MIN || value > INT_MAX)
        return false;
    *number = (int)value;
    return true;
}
