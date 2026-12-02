#ifndef CUSTOM_STRING_H
#define CUSTOM_STRING_H

#include <stddef.h>
#include <stdio.h>

// ########    FONTS COLORS FG  ########//
#define ANSI_FOREGROUND_BLACK "\033[30m"
#define ANSI_FOREGROUND_RED "\033[31m"
#define ANSI_FOREGROUND_GREEN "\033[32m"
#define ANSI_FOREGROUND_YELLOW "\033[33m"
#define ANSI_FOREGROUND_BLUE "\033[34m"
#define ANSI_FOREGROUND_MAGENTA "\033[35m"
#define ANSI_FOREGROUND_CYAN "\033[36m"
#define ANSI_FOREGROUND_WHITE "\033[37m"

// ########    FONTS COLORS BG  ########//
#define ANSI_BACKGROUND_BLACK "\033[40m"
#define ANSI_BACKGROUND_RED "\033[41m"
#define ANSI_BACKGROUND_GREEN "\033[42m"
#define ANSI_BACKGROUND_YELLOW "\033[43m"
#define ANSI_BACKGROUND_BLUE "\033[44m"
#define ANSI_BACKGROUND_MAGENTA "\033[45m"
#define ANSI_BACKGROUND_CYAN "\033[46m"
#define ANSI_BACKGROUND_WHITE "\033[47m"

// ########    FONTS EFFECTS    ########//
#define ANSI_EFFECT_RESET "\033[0m"
#define ANSI_EFFECT_BOLD "\033[1m"
#define ANSI_EFFECT_DIM "\033[2m"
#define ANSI_EFFECT_ITALIC "\033[3m"
#define ANSI_EFFECT_UNDERLINE "\033[4m"

// ########    PROTOTYPES      ########//
extern void print_test(char content[]);

// Memory for a string or a list, or more memory for one that exists; ends the program if there is none
extern void *allocate_more(void *memory, size_t size);

// A copy of the string in memory of its own, which the caller frees
extern char *copy_string(const char *content);

// Write the string between quotes as JSON, with its quotes, backslashes and control characters escaped
extern void write_json_string(FILE *output, const char *content);

#endif
