// What every file of the shell uses: memory that never comes back NULL, a text that grows, and the two kinds
// of message that the shell writes to the standard error, complaints and the steps of --trace.
//
// No file of the shell writes through a FILE. What is left in the buffer of a FILE when fork() is called
// exists twice afterwards, and may be written twice.
#ifndef SUPPORT_H
#define SUPPORT_H
#include <stdbool.h>
#include <stddef.h>

// realloc() for an array of count elements; ends the process when there is no memory.
void *resize(void *array, size_t count, size_t element_size);

// For an array that grows by one element at a time: makes sure that there is room for one after the first
// count. The size doubles whenever the count is a power of two.
void *make_room(void *array, size_t count, size_t element_size);

struct text {
    char *characters; // always ends with a null character, once something was added
    size_t length, capacity;
};
void add_character(struct text *text, char character);
void add_string(struct text *text, const char *string);
// Gives the characters to the caller, who frees them, and leaves the text empty.
char *take_characters(struct text *text);

// The names that start each complaint: the shell or the script, and the line that is running.
void set_complaint_name(const char *name);
void set_complaint_line(int line);
void complain(const char *format, ...) __attribute__((format(printf, 1, 2)));

// Moves a descriptor of the shell to 10 or above, where no redirection reaches it, and marks it to be closed
// by exec. Returns the new one, or -1.
int move_out_of_reach(int descriptor);

// From this call on, trace() writes; before it, trace() does nothing.
void start_trace(void);
void set_trace_process(const char *name, int number);
void trace(const char *format, ...) __attribute__((format(printf, 1, 2)));

#endif
