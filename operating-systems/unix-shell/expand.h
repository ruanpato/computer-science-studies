// Turns the words of a command, as they were typed, into its arguments: takes the quotes away and puts the
// values of the variables in.
#ifndef EXPAND_H
#define EXPAND_H
#include "shell.h"

struct arguments {
    char **values; // a NULL follows the last one, as execvp() wants
    int count;
};

// Adds the arguments that a word stands for. The value of a variable outside double quotes is cut at its
// blanks, so a word may become several arguments, or none. Returns false, after a complaint, when the value
// has a pattern of file names, which sh would look for.
bool expand_word(const struct shell *shell, const char *word, struct arguments *arguments);

// The only text that a word stands for, blanks included, as after a redirection. The caller frees it.
char *expand_file_name(const struct shell *shell, const char *word);

void free_arguments(struct arguments *arguments);

#endif
