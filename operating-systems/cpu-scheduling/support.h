// What every file of the simulator uses: memory that never comes back NULL, numbers read with a range, and
// colours that can be turned off.
#ifndef SUPPORT_H
#define SUPPORT_H
#include <stdbool.h>
#include <stddef.h>

#define BOLD "1"
#define GREEN "32"

// realloc() for an array of count elements; ends the program with a message when there is no memory.
void *resize_array(void *array, size_t count, size_t element_size);

// Reads a whole number from minimum to maximum. The text must hold the number and nothing else.
bool parse_number(const char *text, int minimum, int maximum, int *number);

// Colours start on when standard output is a terminal and the NO_COLOR variable is not set or is empty.
void detect_colours(void);
void turn_colours_off(void);

// Both print nothing while the colours are off.
void start_colour(const char *code);
void end_colour(void);

#endif
