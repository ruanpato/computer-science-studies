// Reading from the keyboard, shared by the functions and structs lists. Each function prints a prompt, reads
// one value and gives it back through a pointer; what it returns says whether the value is there.
#ifndef INPUT_H
#define INPUT_H

#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

// Reads a whole number from minimum to maximum. Anything else gets a message, and value stays as it was.
static inline bool read_number(const char *prompt, long minimum, long maximum, long *value) {
    long typed;
    printf("%s\n", prompt);
    if (scanf("%ld", &typed) != 1 || typed < minimum || typed > maximum) {
        fprintf(stderr, "Type a whole number from %ld to %ld.\n", minimum, maximum);
        return false;
    }
    *value = typed;
    return true;
}

// Reads a line without the spaces at its ends into text, which has room for size characters, counting the
// '\0'.
static inline bool read_text(const char *prompt, char *text, int size) {
    int c, length = 0;
    bool fits = true;
    printf("%s\n", prompt);
    do
        c = getchar();
    while (c != EOF && isspace(c));
    for (; c != EOF && c != '\n'; c = getchar()) {
        if (length < size - 1)
            text[length++] = (char)c;
        else if (!isspace(c))
            fits = false;
    }
    while (length > 0 && isspace((unsigned char)text[length - 1]))
        length--;
    text[length] = '\0';
    if (length == 0 || !fits) {
        fprintf(stderr, "Type a text of 1 to %d characters.\n", size - 1);
        return false;
    }
    return true;
}

#endif
