// What the command programs of this folder share: reading one command per line, and colours that can be
// turned off.
#ifndef CONSOLE_H
#define CONSOLE_H

#include <stdbool.h>
#include <stddef.h>

typedef enum { NO_COLOR_AT_ALL, RED, GREEN, YELLOW, CYAN, GREY } color_t;

// Reads the options of the program. --no-color turns the colours off, and so do the NO_COLOR variable, a dumb
// terminal and an output that is not a terminal. Returns false, after saying why, when an option is unknown.
bool console_start(int argc, char **argv);

// The sequence that starts a colour and the one that ends it, or "" when colours are off.
const char *color_on(color_t color);
const char *color_off(void);

// Prints the prompt and reads one line, without its newline, into line. When the input is not a terminal, it
// prints the line too, so that a recorded session reads like a typed one. A line that does not fit is refused
// with a message and the next one is read. Returns false at the end of the input.
bool read_command(char *line, size_t size);

// Cuts the next word out of *text, and moves *text to what follows it. Returns "" when there is none.
char *next_word(char **text);

// Reads a whole number that takes up the whole word. Returns false for anything else, and for a number that
// does not fit in an int.
bool parse_int(const char *word, int *number);

#endif
