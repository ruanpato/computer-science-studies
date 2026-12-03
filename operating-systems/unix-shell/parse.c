#define _DEFAULT_SOURCE // strndup()
#include "parse.h"
#include "support.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum token { WORD, REDIRECTION, PIPE, AND, OR, SEMICOLON, DOUBLE_SEMICOLON, AMPERSAND, NEWLINE, END };

static const char *const token_names[] = {"word",  "redirection", "\"|\"", "\"&&\"",  "\"||\"",
                                          "\";\"", "\";;\"",      "\"&\"", "newline", "end of file"};

struct parser {
    const char *at;
    int line;
    bool at_end;
    enum parse_result result; // PARSED until something stops the parser
    char *problem;

    enum token token; // the one that comes next
    const char *token_start, *previous_end;
    struct text word;               // of a WORD
    struct redirection redirection; // of a REDIRECTION, still without its target
};

int name_length(const char *text) {
    int length = 0;
    while (text[length] == '_' || (text[length] >= 'a' && text[length] <= 'z') ||
           (text[length] >= 'A' && text[length] <= 'Z') ||
           (length > 0 && text[length] >= '0' && text[length] <= '9'))
        length++;
    return length;
}

// ---------------------------------------------------------------- what stops the parser

static bool fail(struct parser *parser, enum parse_result result, const char *before, const char *after) {
    if (parser->result != PARSED)
        return false;
    parser->result = result;
    if (result == WRONG) {
        struct text problem = {0};
        add_string(&problem, before);
        add_string(&problem, after);
        parser->problem = take_characters(&problem);
    }
    return false;
}

static bool refuse(struct parser *parser, const char *what) {
    return fail(parser, WRONG, "not supported: ", what);
}

// The source ended before the command did.
static bool unfinished(struct parser *parser, const char *problem) {
    return fail(parser, parser->at_end ? WRONG : NEEDS_MORE, "Syntax error: ", problem);
}

static bool unexpected(struct parser *parser) {
    if (parser->token == END)
        return unfinished(parser, "end of file unexpected");
    char problem[64];
    snprintf(problem, sizeof problem, "%s unexpected", token_names[parser->token]);
    return fail(parser, WRONG, "Syntax error: ", problem);
}

// ---------------------------------------------------------------- from characters to tokens

static void keep(struct parser *parser) {
    if (*parser->at == '\n')
        parser->line++;
    add_character(&parser->word, *parser->at++);
}

// A backslash and a line end are nothing at all: the line goes on in the next one.
static bool skip_continuation(struct parser *parser) {
    if (parser->at[0] != '\\' || parser->at[1] != '\n')
        return false;
    parser->at += 2;
    parser->line++;
    if (*parser->at == '\0' && !parser->at_end)
        fail(parser, NEEDS_MORE, "", "");
    return true;
}

static bool scan_backslash(struct parser *parser) {
    if (parser->at[1] == '\0' && !parser->at_end)
        return fail(parser, NEEDS_MORE, "", "");
    keep(parser);
    if (*parser->at != '\0')
        keep(parser);
    return true;
}

// Keeps a "$" and looks at what follows. Only $NAME, ${NAME}, $?, $$ and $! stand for something here.
static bool scan_dollar(struct parser *parser) {
    const char *after = parser->at + 1;
    if (*after == '(')
        return refuse(parser, "$(...), a command or a sum inside another command");
    if (*after != '\0' && strchr("@*#-0123456789", *after) != NULL)
        return refuse(parser, "the arguments and options of a script, such as $1 and $@");
    if (*after == '{') {
        int length = name_length(after + 1);
        if (length == 0 || after[1 + length] != '}')
            return refuse(parser, "${...} with more than the name of a variable");
        for (int i = 0; i < length + 3; i++)
            keep(parser);
        return true;
    }
    keep(parser);
    if (*parser->at != '\0' && strchr("?$!", *parser->at) != NULL)
        keep(parser);
    return true;
}

static bool scan_quotes(struct parser *parser) {
    char quote = *parser->at;
    keep(parser);
    while (*parser->at != quote) {
        if (*parser->at == '\0')
            return unfinished(parser, "Unterminated quoted string");
        if (quote == '"' && skip_continuation(parser))
            continue;
        bool scanned = true;
        if (quote == '"' && *parser->at == '\\')
            scanned = scan_backslash(parser);
        else if (quote == '"' && *parser->at == '$')
            scanned = scan_dollar(parser);
        else if (quote == '"' && *parser->at == '`')
            scanned = refuse(parser, "`...`, a command inside another command");
        else
            keep(parser);
        if (!scanned)
            return false;
    }
    keep(parser);
    return true;
}

// A character outside quotes that sh would expand.
static bool check_bare_character(struct parser *parser) {
    char character = *parser->at;
    char before = parser->word.length > 0 ? parser->word.characters[parser->word.length - 1] : '\0';
    if (character == '`')
        return refuse(parser, "`...`, a command inside another command");
    if (character == '~' && (before == '\0' || before == '=' || before == ':'))
        return refuse(parser, "~ for a home folder; use $HOME, or quote it");
    bool pattern = character == '*' || character == '?';
    if (character == '[')
        pattern = parser->at[strcspn(parser->at, "] \t\n;&|<>")] == ']';
    if (pattern)
        return refuse(parser, "patterns of file names; quote * ? and [ to use them as they are");
    return true;
}

static bool scan_word(struct parser *parser) {
    parser->token = WORD;
    parser->word.length = 0;
    while (*parser->at != '\0' && strchr(" \t\n;&|<>()", *parser->at) == NULL) {
        if (skip_continuation(parser))
            continue;
        bool scanned;
        if (*parser->at == '\'' || *parser->at == '"')
            scanned = scan_quotes(parser);
        else if (*parser->at == '\\')
            scanned = scan_backslash(parser);
        else if (*parser->at == '$')
            scanned = scan_dollar(parser);
        else if ((scanned = check_bare_character(parser)))
            keep(parser);
        if (!scanned)
            return false;
    }
    return true;
}

// Recognises "<", ">", ">>", "<&" and ">&", with the digit of the descriptor that may come right before them.
static bool scan_redirection(struct parser *parser) {
    const char *at = parser->at;
    bool numbered = *at >= '0' && *at <= '9';
    int number = numbered ? *at++ - '0' : 0;
    if (*at != '<' && *at != '>')
        return false;
    bool input = *at == '<';
    parser->token = REDIRECTION;
    parser->redirection.kind = input ? READ_FILE : WRITE_FILE;
    parser->redirection.descriptor = numbered ? number : input ? 0 : 1;
    at++;
    if (*at == '&') {
        parser->redirection.kind = COPY_DESCRIPTOR;
        at++;
    } else if (*at == '>' && !input) {
        parser->redirection.kind = APPEND_FILE;
        at++;
    } else if (input && (*at == '<' || *at == '>')) {
        refuse(parser, *at == '<' ? "<<, text given in the next lines" : "<>, a file to read and to write");
    } else if (!input && *at == '|') {
        refuse(parser, ">|; > already replaces the file");
    }
    parser->at = at;
    return true;
}

static void scan_operator(struct parser *parser) {
    static const struct {
        const char *text;
        enum token token;
    } operators[] = {{"&&", AND},      {"||", OR},  {";;", DOUBLE_SEMICOLON}, {";", SEMICOLON},
                     {"&", AMPERSAND}, {"|", PIPE}, {"\n", NEWLINE}};
    for (size_t i = 0; i < sizeof operators / sizeof *operators; i++) {
        size_t length = strlen(operators[i].text);
        if (strncmp(parser->at, operators[i].text, length) == 0) {
            parser->token = operators[i].token;
            parser->at += length;
            return;
        }
    }
    refuse(parser, "parentheses: groups of commands and functions");
}

static void next_token(struct parser *parser) {
    parser->previous_end = parser->at;
    while (*parser->at == ' ' || *parser->at == '\t' || skip_continuation(parser))
        if (*parser->at == ' ' || *parser->at == '\t')
            parser->at++;
    if (*parser->at == '#')
        parser->at += strcspn(parser->at, "\n");
    parser->token_start = parser->at;
    if (*parser->at == '\0')
        parser->token = END;
    else if (!scan_redirection(parser)) {
        if (strchr("\n;&|()", *parser->at) != NULL)
            scan_operator(parser);
        else
            scan_word(parser);
    }
}

// ---------------------------------------------------------------- from tokens to commands

// The first word of a command may be something else in sh.
static bool check_first_word(struct parser *parser) {
    static const char *const reserved[] = {"!",    "{",  "}",   "case", "do",   "done",  "elif", "else",
                                           "esac", "fi", "for", "if",   "then", "until", "while"};
    const char *word = parser->word.characters;
    for (size_t i = 0; i < sizeof reserved / sizeof *reserved; i++)
        if (strcmp(word, reserved[i]) == 0)
            return refuse(parser, "the language of scripts: ! { } if for while until case");
    int length = name_length(word);
    if (length > 0 && word[length] == '=')
        return refuse(parser, "NAME=value before or without a command; use export NAME=value");
    return true;
}

static bool parse_redirection(struct parser *parser, struct command *command) {
    struct redirection redirection = parser->redirection;
    next_token(parser);
    if (parser->result != PARSED)
        return false;
    if (parser->token != WORD)
        return unexpected(parser);
    const char *target = parser->word.characters;
    if (redirection.kind == COPY_DESCRIPTOR && (target[0] < '0' || target[0] > '9' || target[1] != '\0'))
        return refuse(parser, "<& and >& without a descriptor from 0 to 9");
    redirection.target = take_characters(&parser->word);
    command->redirections =
        make_room(command->redirections, command->redirection_count, sizeof *command->redirections);
    command->redirections[command->redirection_count++] = redirection;
    next_token(parser);
    return parser->result == PARSED;
}

static bool parse_command(struct parser *parser, struct command *command) {
    if (parser->token != WORD && parser->token != REDIRECTION)
        return unexpected(parser);
    command->line = parser->line;
    while (parser->token == WORD || parser->token == REDIRECTION) {
        if (parser->token == REDIRECTION) {
            if (!parse_redirection(parser, command))
                return false;
            continue;
        }
        if (command->word_count == 0 && !check_first_word(parser))
            return false;
        command->words = make_room(command->words, command->word_count, sizeof *command->words);
        command->words[command->word_count++] = take_characters(&parser->word);
        next_token(parser);
        if (parser->result != PARSED)
            return false;
    }
    return true;
}

// The next token, after an operator that lets the command go on in the next lines.
static bool next_token_after_operator(struct parser *parser) {
    do {
        if (parser->token == NEWLINE)
            parser->line++;
        next_token(parser);
    } while (parser->result == PARSED && parser->token == NEWLINE);
    return parser->result == PARSED;
}

static bool parse_pipeline(struct parser *parser, struct pipeline *pipeline) {
    for (;;) {
        pipeline->commands = make_room(pipeline->commands, pipeline->count, sizeof *pipeline->commands);
        struct command *command = &pipeline->commands[pipeline->count++];
        *command = (struct command){0};
        if (!parse_command(parser, command))
            return false;
        if (parser->token != PIPE)
            return true;
        if (!next_token_after_operator(parser))
            return false;
    }
}

static bool parse_sequence(struct parser *parser, struct sequence *sequence) {
    const char *start = parser->token_start;
    enum condition condition = ALWAYS;
    for (;;) {
        sequence->pipelines = make_room(sequence->pipelines, sequence->count, sizeof *sequence->pipelines);
        struct pipeline *pipeline = &sequence->pipelines[sequence->count++];
        *pipeline = (struct pipeline){.condition = condition};
        if (!parse_pipeline(parser, pipeline))
            return false;
        if (parser->token != AND && parser->token != OR)
            break;
        condition = parser->token == AND ? AFTER_SUCCESS : AFTER_FAILURE;
        if (!next_token_after_operator(parser))
            return false;
    }
    sequence->source = strndup(start, (size_t)(parser->previous_end - start));
    if (sequence->source == NULL)
        sequence->source = resize(NULL, 0, 1);
    return true;
}

static bool parse_program(struct parser *parser, struct program *program) {
    next_token(parser);
    while (parser->result == PARSED && parser->token != END) {
        if (parser->token == NEWLINE) {
            parser->line++;
            next_token(parser);
            continue;
        }
        program->sequences = make_room(program->sequences, program->count, sizeof *program->sequences);
        struct sequence *sequence = &program->sequences[program->count++];
        *sequence = (struct sequence){0};
        if (!parse_sequence(parser, sequence))
            return false;
        if (parser->token == SEMICOLON || parser->token == AMPERSAND) {
            sequence->background = parser->token == AMPERSAND;
            next_token(parser);
        } else if (parser->token != NEWLINE && parser->token != END) {
            return unexpected(parser);
        }
    }
    return parser->result == PARSED;
}

enum parse_result parse(const char *source, bool at_end, int *line, struct program *program, char **problem) {
    struct parser parser = {.at = source, .line = *line, .at_end = at_end, .result = PARSED};
    *program = (struct program){0};
    *problem = NULL;
    if (!parse_program(&parser, program)) {
        free_program(program);
        *line = parser.line;
        *problem = parser.problem;
    }
    free(parser.word.characters);
    return parser.result;
}

static void free_command(struct command *command) {
    for (int i = 0; i < command->word_count; i++)
        free(command->words[i]);
    free(command->words);
    for (int i = 0; i < command->redirection_count; i++)
        free(command->redirections[i].target);
    free(command->redirections);
}

void free_program(struct program *program) {
    for (int i = 0; i < program->count; i++) {
        struct sequence *sequence = &program->sequences[i];
        for (int j = 0; j < sequence->count; j++) {
            for (int k = 0; k < sequence->pipelines[j].count; k++)
                free_command(&sequence->pipelines[j].commands[k]);
            free(sequence->pipelines[j].commands);
        }
        free(sequence->pipelines);
        free(sequence->source);
    }
    free(program->sequences);
    *program = (struct program){0};
}
