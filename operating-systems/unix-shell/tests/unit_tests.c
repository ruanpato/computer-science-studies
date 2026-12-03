// The parser and the expansion of words, without starting any process. The Makefile builds it with
// AddressSanitizer and UndefinedBehaviorSanitizer, so memory that is lost or read past its end also fails the
// tests.
#define _DEFAULT_SOURCE // setenv()
#include "../expand.h"
#include "../parse.h"
#include "../support.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int failures;

static void check(const char *what, const char *source, const char *expected, const char *found) {
    if (strcmp(expected, found) == 0)
        return;
    failures++;
    printf("FAILED  %s\n  source:   %s\n  expected: %s\n  found:    %s\n", what, source, expected, found);
}

// ---------------------------------------------------------------- the parser

// Writes a program as text: {word word 0<file} for a command, with | && || between them and & or ; after each
// sequence.
static void describe(const struct program *program, struct text *text) {
    static const char *const signs[] = {"<", ">", ">>", "=&"};
    for (int i = 0; i < program->count; i++) {
        const struct sequence *sequence = &program->sequences[i];
        for (int j = 0; j < sequence->count; j++) {
            const struct pipeline *pipeline = &sequence->pipelines[j];
            if (pipeline->condition != ALWAYS)
                add_string(text, pipeline->condition == AFTER_SUCCESS ? " && " : " || ");
            for (int k = 0; k < pipeline->count; k++) {
                const struct command *command = &pipeline->commands[k];
                add_string(text, k > 0 ? " | {" : "{");
                for (int w = 0; w < command->word_count; w++) {
                    add_string(text, w > 0 ? " " : "");
                    add_string(text, command->words[w]);
                }
                for (int r = 0; r < command->redirection_count; r++) {
                    const struct redirection *redirection = &command->redirections[r];
                    char descriptor[16];
                    snprintf(descriptor, sizeof descriptor, " %d", redirection->descriptor);
                    add_string(text, descriptor);
                    add_string(text, signs[redirection->kind]);
                    add_string(text, redirection->target);
                }
                add_string(text, "}");
            }
        }
        add_string(text, sequence->background ? " & " : " ; ");
    }
}

static void check_parse(const char *source, bool at_end, const char *expected) {
    int line = 1;
    struct program program;
    char *problem;
    struct text found = {0};
    add_string(&found, "");
    enum parse_result result = parse(source, at_end, &line, &program, &problem);
    if (result == NEEDS_MORE) {
        add_string(&found, "more");
    } else if (result == WRONG) {
        char start[32];
        snprintf(start, sizeof start, "%d: ", line);
        add_string(&found, start);
        add_string(&found, problem);
        free(problem);
    } else {
        describe(&program, &found);
    }
    check("parse", source, expected, found.characters);
    free_program(&program);
    free(found.characters);
}

static void test_commands(void) {
    check_parse("", false, "");
    check_parse(" \t # only a comment\n\n", false, "");
    check_parse("stir the  soup\n", false, "{stir the soup} ; ");
    check_parse("a;b&c\nd", false, "{a} ; {b} & {c} ; {d} ; ");
    check_parse("a|b | c && d||e &", false, "{a} | {b} | {c} && {d} || {e} & ");
    check_parse("a <in >out 2>>log 5<&0 2>&1 b\n", false, "{a b 0<in 1>out 2>>log 5=&0 2=&1} ; ");
    check_parse("a 10>b c2>d 3 >e\n", false, "{a 10 c2 3 1>b 1>d 1>e} ; ");
    check_parse("a 'b c' \"d;e\" f\\ g h#i\n", false, "{a 'b c' \"d;e\" f\\ g h#i} ; ");
    check_parse("a \\\n b\\\nc \"d\\\ne\"\n", false, "{a bc \"de\"} ; ");
    check_parse("a |\n\n # nothing\n b\n", false, "{a} | {b} ; ");
    check_parse("[ a ] x$y ${y}z $? $$ $! $\n", false, "{[ a ] x$y ${y}z $? $$ $! $} ; ");
    check_parse("a '*' \"?\" \\[x] b~ '$(c)' '`' X=1\n", false, "{a '*' \"?\" \\[x] b~ '$(c)' '`' X=1} ; ");
}

static void test_unfinished(void) {
    const char *const sources[] = {"a 'b\n",       "a \"b\n", "a |\n",    "a &&\n",
                                   "a ||\n # b\n", "a \\\n",  "a \"\\\n", "a \\"};
    for (size_t i = 0; i < sizeof sources / sizeof *sources; i++)
        check_parse(sources[i], false, "more");
    check_parse("a\n'b\n", true, "3: Syntax error: Unterminated quoted string");
    check_parse("a |\n", true, "2: Syntax error: end of file unexpected");
    check_parse("a >", true, "1: Syntax error: end of file unexpected");
    check_parse("a \\", true, "{a \\} ; ");
}

static void test_wrong(void) {
    static const char *const wrong[][2] = {
        {"a >\n", "newline unexpected"},      {"| a\n", "\"|\" unexpected"},
        {"a ; ; b\n", "\";\" unexpected"},    {"a ;; b\n", "\";;\" unexpected"},
        {"a && || b\n", "\"||\" unexpected"}, {"a > > b\n", "redirection unexpected"},
        {"a & & b\n", "\"&\" unexpected"},    {"a || && b\n", "\"&&\" unexpected"},
    };
    for (size_t i = 0; i < sizeof wrong / sizeof *wrong; i++) {
        char expected[64];
        snprintf(expected, sizeof expected, "1: Syntax error: %s", wrong[i][1]);
        check_parse(wrong[i][0], false, expected);
    }
    check_parse("good\nline\n| bad\n", false, "3: Syntax error: \"|\" unexpected");
}

// What sh reads in another way must be refused, or the line would do something else.
static void test_refused(void) {
    static const char *const refused[][2] = {
        {"ls *.c\n", "patterns of file names; quote * ? and [ to use them as they are"},
        {"ls a?\n", "patterns of file names; quote * ? and [ to use them as they are"},
        {"ls [ab].c\n", "patterns of file names; quote * ? and [ to use them as they are"},
        {"cd ~\n", "~ for a home folder; use $HOME, or quote it"},
        {"export A=~/b\n", "~ for a home folder; use $HOME, or quote it"},
        {"echo $(ls)\n", "$(...), a command or a sum inside another command"},
        {"echo \"$((1 + 1))\"\n", "$(...), a command or a sum inside another command"},
        {"echo `ls`\n", "`...`, a command inside another command"},
        {"echo \"`ls`\"\n", "`...`, a command inside another command"},
        {"echo $1\n", "the arguments and options of a script, such as $1 and $@"},
        {"echo \"$@\"\n", "the arguments and options of a script, such as $1 and $@"},
        {"echo ${A:-b}\n", "${...} with more than the name of a variable"},
        {"echo \"${#A}\"\n", "${...} with more than the name of a variable"},
        {"A=1\n", "NAME=value before or without a command; use export NAME=value"},
        {"A=1 env\n", "NAME=value before or without a command; use export NAME=value"},
        {"if true\n", "the language of scripts: ! { } if for while until case"},
        {"! true\n", "the language of scripts: ! { } if for while until case"},
        {"{ ls\n", "the language of scripts: ! { } if for while until case"},
        {"(ls)\n", "parentheses: groups of commands and functions"},
        {"f() ls\n", "parentheses: groups of commands and functions"},
        {"cat << end\n", "<<, text given in the next lines"},
        {"cat <> a\n", "<>, a file to read and to write"},
        {"ls >| a\n", ">|; > already replaces the file"},
        {"ls >&-\n", "<& and >& without a descriptor from 0 to 9"},
        {"ls >& a\n", "<& and >& without a descriptor from 0 to 9"},
    };
    for (size_t i = 0; i < sizeof refused / sizeof *refused; i++) {
        char expected[160];
        snprintf(expected, sizeof expected, "1: not supported: %s", refused[i][1]);
        check_parse(refused[i][0], false, expected);
    }
}

// ---------------------------------------------------------------- the words

static const struct shell shell = {.status = 42, .pid = 1234};

static void check_expand(const char *word, const char *expected) {
    struct arguments arguments = {0};
    struct text found = {0};
    add_string(&found, "");
    if (!expand_word(&shell, word, &arguments))
        add_string(&found, "refused");
    for (int i = 0; i < arguments.count; i++) {
        add_string(&found, "<");
        add_string(&found, arguments.values[i]);
        add_string(&found, ">");
    }
    check("expand_word", word, expected, found.characters);
    free_arguments(&arguments);
    free(found.characters);
}

static void test_words(void) {
    setenv("SOUP", "hot  soup", 1);
    setenv("EDGES", " a b ", 1);
    setenv("EMPTY", "", 1);
    setenv("STAR", "*.c", 1);
    unsetenv("UNSET");
    check_expand("plain", "<plain>");
    check_expand("''", "<>");
    check_expand("a''b\"c\"'d e'", "<abcd e>");
    check_expand("$SOUP", "<hot><soup>");
    check_expand("\"$SOUP\"", "<hot  soup>");
    check_expand("'$SOUP'", "<$SOUP>");
    check_expand("\\$SOUP", "<$SOUP>");
    check_expand("big${SOUP}s", "<bighot><soups>");
    check_expand("x$EDGES'y'", "<x><a><b><y>");
    check_expand("$EDGES", "<a><b>");
    check_expand("$EMPTY$UNSET", "");
    check_expand("\"$EMPTY\"", "<>");
    check_expand("a$EMPTY", "<a>");
    check_expand("$?", "<42>");
    check_expand("\"$?$$\"", "<421234>");
    check_expand("$!", ""); // nothing in the background yet
    check_expand("$", "<$>");
    check_expand("\"a\\b\\$\\\"\\\\\\`\"", "<a\\b$\"\\`>");
    check_expand("a\\", "<a\\>");
    check_expand("$STAR", "refused");
    check_expand("\"$STAR\"", "<*.c>");

    char *file = expand_file_name(&shell, "$SOUP\"!\"");
    check("expand_file_name", "$SOUP\"!\"", "hot  soup!", file);
    free(file);
}

int main(void) {
    test_commands();
    test_unfinished();
    test_wrong();
    test_refused();
    test_words();
    if (failures == 0)
        printf("the parser and the words: ok\n");
    return failures > 0;
}
