// Turns the text of a command line into the commands to run. The grammar is a part of that of sh:
//
//   program     = { sequence ( ";" | "&" | newline ) }        "&" leaves the sequence in the background
//   sequence    = pipeline { ( "&&" | "||" ) pipeline }
//   pipeline    = command { "|" command }
//   command     = { word | redirection }                      at least one
//   redirection = [ digit ] ( "<" | ">" | ">>" ) word  |  [ digit ] ( "<&" | ">&" ) digit
//
// What sh would read in another way, such as a file name pattern, is refused with a message.
#ifndef PARSE_H
#define PARSE_H
#include <stdbool.h>

enum redirection_kind { READ_FILE, WRITE_FILE, APPEND_FILE, COPY_DESCRIPTOR };

struct redirection {
    enum redirection_kind kind;
    int descriptor; // the one that changes
    char *target;   // the file, or the digit of the descriptor to copy
};

// The words are kept as they were typed, with their quotes and variables: expand.h turns them into arguments
// when the command runs.
struct command {
    char **words;
    int word_count;
    struct redirection *redirections;
    int redirection_count;
    int line;
};

enum condition { ALWAYS, AFTER_SUCCESS, AFTER_FAILURE };

struct pipeline {
    enum condition condition; // about the pipeline before it
    struct command *commands;
    int count;
};

struct sequence {
    struct pipeline *pipelines;
    int count;
    bool background;
    char *source; // as it was typed, for the list of jobs
};

struct program {
    struct sequence *sequences;
    int count;
};

enum parse_result {
    PARSED,
    NEEDS_MORE, // it ends inside quotes, or after "|", "&&", "||" or a backslash: another line may finish it
    WRONG
};

// Reads the source, whose first line has the number *line. With at_end there are no more lines, and what is
// not finished is wrong. Unless the result is PARSED, the program is empty. With WRONG, *problem says why and
// *line where; the caller frees it.
enum parse_result parse(const char *source, bool at_end, int *line, struct program *program, char **problem);
void free_program(struct program *program);

// The length of the variable name at the start of the text, or 0.
int name_length(const char *text);

#endif
