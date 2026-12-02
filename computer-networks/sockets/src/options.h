/* Reading the command line: numbers with limits, and errors that say what to do next. */
#ifndef OPTIONS_H
#define OPTIONS_H

#include <stdbool.h>

/* Exit status of every program: 0 when it worked, 1 when the network failed, 2 for a wrong command line. */
enum { EXIT_OK = 0, EXIT_NETWORK = 1, EXIT_USAGE = 2 };

/* Ends the program with status 2 after printing the message and how to get help. */
_Noreturn void usage_error(const char *program, const char *format, ...);

/* The number written in the text, or the end of the program when it is not one or not between the limits. */
int parse_number(const char *program, const char *what, const char *text, int low, int high);

/* Whether the stream takes colours: it is a terminal, --no-color was not given and NO_COLOR is not set. */
bool use_colors(int fd, bool no_color_option);

#endif
