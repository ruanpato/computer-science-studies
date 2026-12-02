// What the files of the simulator use, and those of the page replacement simulator next to it: memory that
// never comes back NULL, numbers and options read with a range, and colours that can be turned off.
#ifndef SUPPORT_H
#define SUPPORT_H
#include <stdbool.h>
#include <stddef.h>

#define BOLD "1"
#define RED "31"
#define GREEN "32"
#define YELLOW "33"
#define BLUE "34"
#define MAGENTA "35"

// realloc() for an array of count elements; ends the program with a message when there is no memory.
void *resize_array(void *array, size_t count, size_t element_size);

// Reads a whole number from minimum to maximum. The text must hold the number and nothing else.
bool parse_number(const char *text, int minimum, int maximum, int *number);

// Prints the problem and where the help is, and returns the status the program ends with. The detail may be
// NULL.
int usage_error(const char *program, const char *problem, const char *detail);

// An option of the command line with a number after it.
struct number_option {
    const char *name;
    int commands; // the ones that take it, as a sum of powers of two
    int minimum, maximum;
    int *number;
};

// Looks for the option and stores its value. Returns 0, or the status of usage_error() when the command does
// not take the option or the value is out of range. The value is NULL when the command line ends at the
// option.
int read_number_option(const char *program, const struct number_option *options, size_t count, int command,
                       const char *name, const char *value);

// Colours start on when standard output is a terminal and the NO_COLOR variable is not set or is empty.
void detect_colours(void);
void turn_colours_off(void);

// Both print nothing while the colours are off.
void start_colour(const char *code);
void end_colour(void);

#endif
