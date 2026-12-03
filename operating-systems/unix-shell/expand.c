#include "expand.h"
#include "parse.h"
#include "support.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct expansion {
    const struct shell *shell;
    struct arguments *arguments; // NULL when the word must stay whole
    struct text argument;        // the one that is growing
    bool started;                // "" is an argument, and an empty variable is not
};

static void finish_argument(struct expansion *expansion) {
    if (!expansion->started)
        return;
    struct arguments *arguments = expansion->arguments;
    arguments->values = make_room(arguments->values, arguments->count + 1, sizeof *arguments->values);
    arguments->values[arguments->count++] = take_characters(&expansion->argument);
    arguments->values[arguments->count] = NULL;
    expansion->started = false;
}

static bool has_pattern(const char *value) {
    const char *bracket = strchr(value, '[');
    return strpbrk(value, "*?") != NULL || (bracket != NULL && strchr(bracket, ']') != NULL);
}

static bool add_value(struct expansion *expansion, const char *value, bool quoted) {
    if (quoted || expansion->arguments == NULL) {
        add_string(&expansion->argument, value);
        return true;
    }
    if (has_pattern(value)) {
        complain("not supported: patterns of file names in a variable; write it inside double quotes");
        return false;
    }
    for (; *value != '\0'; value++) {
        if (*value == ' ' || *value == '\t' || *value == '\n') {
            finish_argument(expansion);
        } else {
            add_character(&expansion->argument, *value);
            expansion->started = true;
        }
    }
    return true;
}

// Adds what a "$" stands for and returns what comes after it, or NULL when the value cannot be used.
static const char *expand_dollar(struct expansion *expansion, const char *at, bool quoted) {
    const struct shell *shell = expansion->shell;
    char number[32] = "";
    switch (*++at) {
    case '?':
        snprintf(number, sizeof number, "%d", shell->status);
        break;
    case '$':
        snprintf(number, sizeof number, "%ld", (long)shell->pid);
        break;
    case '!':
        if (shell->last_background != 0)
            snprintf(number, sizeof number, "%ld", (long)shell->last_background);
        break;
    default: {
        bool braces = *at == '{';
        at += braces;
        int length = name_length(at);
        if (length == 0) { // a "$" on its own
            add_character(&expansion->argument, '$');
            expansion->started = true;
            return at;
        }
        struct text name = {0};
        for (int i = 0; i < length; i++)
            add_character(&name, at[i]);
        const char *value = getenv(name.characters);
        free(name.characters);
        bool added = add_value(expansion, value != NULL ? value : "", quoted);
        return added ? at + length + braces : NULL;
    }
    }
    add_value(expansion, number, quoted);
    return at + 1;
}

static bool expand(struct expansion *expansion, const char *at) {
    char quote = '\0';
    while (*at != '\0') {
        if (*at == quote) {
            quote = '\0';
            at++;
        } else if (quote == '\0' && (*at == '\'' || *at == '"')) {
            quote = *at++;
            expansion->started = true;
        } else if (*at == '$' && quote != '\'') {
            at = expand_dollar(expansion, at, quote == '"');
            if (at == NULL)
                return false;
        } else {
            // Inside double quotes, a backslash stays unless it comes before one of these.
            bool escapes = *at == '\\' && quote != '\'' && at[1] != '\0' &&
                           (quote == '\0' || strchr("$`\"\\", at[1]) != NULL);
            at += escapes;
            add_character(&expansion->argument, *at++);
            expansion->started = true;
        }
    }
    return true;
}

bool expand_word(const struct shell *shell, const char *word, struct arguments *arguments) {
    struct expansion expansion = {.shell = shell, .arguments = arguments};
    bool expanded = expand(&expansion, word);
    if (expanded)
        finish_argument(&expansion);
    free(expansion.argument.characters);
    return expanded;
}

char *expand_file_name(const struct shell *shell, const char *word) {
    struct expansion expansion = {.shell = shell};
    expand(&expansion, word);
    return take_characters(&expansion.argument);
}

void free_arguments(struct arguments *arguments) {
    for (int i = 0; i < arguments->count; i++)
        free(arguments->values[i]);
    free(arguments->values);
    *arguments = (struct arguments){0};
}
