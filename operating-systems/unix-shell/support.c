#define _DEFAULT_SOURCE // dprintf() and F_DUPFD_CLOEXEC
#include "support.h"
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void *resize(void *array, size_t count, size_t element_size) {
    void *resized = realloc(array, (count > 0 ? count : 1) * element_size);
    if (resized == NULL) {
        complain("out of memory");
        _exit(2);
    }
    return resized;
}

void *make_room(void *array, size_t count, size_t element_size) {
    if ((count & (count - 1)) != 0)
        return array;
    return resize(array, count > 0 ? 2 * count : 1, element_size);
}

static void add_bytes(struct text *text, const char *bytes, size_t count) {
    if (text->length + count + 1 > text->capacity) {
        text->capacity = 2 * (text->length + count + 1);
        text->characters = resize(text->characters, text->capacity, 1);
    }
    memcpy(text->characters + text->length, bytes, count);
    text->length += count;
    text->characters[text->length] = '\0';
}

void add_character(struct text *text, char character) {
    add_bytes(text, &character, 1);
}

void add_string(struct text *text, const char *string) {
    add_bytes(text, string, strlen(string));
}

char *take_characters(struct text *text) {
    add_bytes(text, "", 0);
    char *characters = text->characters;
    *text = (struct text){0};
    return characters;
}

static const char *complaint_name = "conch";
static int complaint_line;

void set_complaint_name(const char *name) {
    complaint_name = name;
}

void set_complaint_line(int line) {
    complaint_line = line;
}

// One write() for the whole line, so that the lines of processes that run together do not mix.
static void write_line(int descriptor, const char *start, const char *format, va_list arguments) {
    va_list again;
    va_copy(again, arguments);
    int length = vsnprintf(NULL, 0, format, again);
    va_end(again);
    char *message = malloc((size_t)length + 1);
    if (message == NULL)
        return;
    vsnprintf(message, (size_t)length + 1, format, arguments);
    dprintf(descriptor, "%s%s\n", start, message);
    free(message);
}

void complain(const char *format, ...) {
    char start[4096];
    snprintf(start, sizeof start, "%s: %d: ", complaint_name, complaint_line);
    va_list arguments;
    va_start(arguments, format);
    write_line(STDERR_FILENO, start, format, arguments);
    va_end(arguments);
}

int move_out_of_reach(int descriptor) {
    int moved = fcntl(descriptor, F_DUPFD_CLOEXEC, 10);
    if (moved >= 0)
        close(descriptor);
    return moved;
}

static int trace_descriptor = -1;
static char trace_process[32] = "[shell]";

void start_trace(void) {
    trace_descriptor = fcntl(STDERR_FILENO, F_DUPFD_CLOEXEC, 10);
}

void set_trace_process(const char *name, int number) {
    snprintf(trace_process, sizeof trace_process, "[%s %d]", name, number);
}

void trace(const char *format, ...) {
    if (trace_descriptor < 0)
        return;
    char start[48];
    snprintf(start, sizeof start, "%-12s", trace_process);
    va_list arguments;
    va_start(arguments, format);
    write_line(trace_descriptor, start, format, arguments);
    va_end(arguments);
}
