// conch, a small Unix shell: reads command lines from the terminal, a file, a pipe or an argument, and runs
// them.
#define _DEFAULT_SOURCE // setenv() and dprintf()
#include "jobs.h"
#include "parse.h"
#include "run.h"
#include "support.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const char help[] =
    "conch, a small Unix shell\n"
    "\n"
    "Usage:\n"
    "  conch [options]            read command lines from standard input; on a terminal, show a prompt\n"
    "  conch [options] FILE       read them from a file\n"
    "  conch [options] -c LINE    run the line\n"
    "\n"
    "Options:\n"
    "  --trace       write each system call that starts, connects or waits for a process\n"
    "  --no-color    no colours in the prompt; the NO_COLOR variable does the same\n"
    "  --help        this text\n"
    "\n"
    "What a line may have:\n"
    "  a | b             the output of a is the input of b\n"
    "  a < in > out      files in the place of the terminal; >> adds to the end of the file\n"
    "  a 2> file         the errors go to the file; a > file 2>&1 sends both there\n"
    "  a && b, a || b    b runs only if a succeeds, or only if it fails\n"
    "  a ; b             one after the other\n"
    "  a &               a runs in the background\n"
    "  'a b' \"a $B\" \\$  quotes keep blanks and signs; $NAME also works inside the double ones\n"
    "  $? $$ $!          the last status, the process of the shell, the last one in the background\n"
    "\n"
    "Built-ins: cd, exit, export, unset, jobs, fg, bg, wait.\n"
    "On a terminal, Ctrl-C ends the running command, Ctrl-Z stops it, and Ctrl-D leaves the shell.\n";

struct input {
    int descriptor;
    const char *line; // of -c, or NULL
};

enum read_result { LINE, NO_MORE_LINES, GIVEN_UP };

// Adds the next line to the text. It reads one character at a time because the programs that the shell starts
// share its standard input: what the shell read past the end of the line would be missing for them.
static enum read_result read_line(const struct shell *shell, struct input *input, struct text *source) {
    size_t before = source->length;
    for (;;) {
        char character = '\0';
        if (input->line != NULL) {
            if (*input->line == '\0')
                break;
            character = *input->line++;
        } else {
            if (shell->interactive && !wait_for_input(input->descriptor))
                return GIVEN_UP;
            ssize_t count = read(input->descriptor, &character, 1);
            if (count < 0 && errno == EINTR)
                continue;
            if (count <= 0)
                break;
            if (character == '\0')
                continue; // sh skips them too
        }
        add_character(source, character);
        if (character == '\n')
            return LINE;
    }
    return source->length > before ? LINE : NO_MORE_LINES;
}

// ---------------------------------------------------------------- the prompt

static bool colours;

static void show_prompt(const struct shell *shell, bool continuing) {
    if (!shell->interactive)
        return;
    const char *folder = getenv("PWD");
    const char *slash = folder != NULL ? strrchr(folder, '/') : NULL;
    if (slash != NULL && slash[1] != '\0')
        folder = slash + 1;
    char status[32] = "";
    if (shell->status != 0)
        snprintf(status, sizeof status, colours ? " \033[31m[%d]\033[0m" : " [%d]", shell->status);
    if (continuing)
        dprintf(STDERR_FILENO, "> ");
    else
        dprintf(STDERR_FILENO, colours ? "\033[34mconch:%s\033[0m%s$ " : "conch:%s%s$ ",
                folder != NULL ? folder : "?", status);
}

// ---------------------------------------------------------------- the loop

// Reads a whole command, which may take several lines, and moves *line past it. The program stays empty when
// there is nothing to run. Returns false at the end of the input.
static bool read_program(struct shell *shell, struct input *input, int *line, struct program *program) {
    struct text source = {0};
    enum parse_result result = NEEDS_MORE;
    *program = (struct program){0};
    show_prompt(shell, false);
    while (result == NEEDS_MORE) {
        enum read_result read = read_line(shell, input, &source);
        if (read == GIVEN_UP) {
            dprintf(STDERR_FILENO, "\n");
            shell->status = 128 + SIGINT;
            break;
        }
        if (read == NO_MORE_LINES && source.length == 0)
            return false;
        int problem_line = *line;
        char *problem;
        result = parse(source.characters, read == NO_MORE_LINES, &problem_line, program, &problem);
        if (result == WRONG) {
            set_complaint_line(problem_line);
            complain("%s", problem);
            free(problem);
            shell->status = 2;
            shell->leaving = !shell->interactive;
        } else if (result == NEEDS_MORE) {
            show_prompt(shell, true);
        }
    }
    for (size_t i = 0; i < source.length; i++)
        *line += source.characters[i] == '\n';
    free(source.characters);
    return true;
}

static void run_lines(struct shell *shell, struct input *input) {
    int line = 1;
    bool warned = false;
    while (!shell->leaving) {
        struct program program;
        if (shell->interactive)
            report_changes(shell);
        if (!read_program(shell, input, &line, &program))
            shell->leaving = true;
        run_program(shell, &program);
        free_program(&program);
        // A stopped job has nobody to continue it once the shell is gone, so leaving takes a second try.
        if (shell->leaving && shell->interactive && any_job_stopped() && !warned) {
            dprintf(STDERR_FILENO,
                    "\nThere are stopped jobs. Leave again to abandon them; jobs shows them.\n");
            shell->leaving = false;
            warned = true;
        } else {
            warned = false;
        }
    }
}

static int usage_error(const char *problem, const char *argument) {
    dprintf(STDERR_FILENO, "conch: %s%s\nTry: conch --help\n", problem, argument);
    return 2;
}

int main(int argc, char **argv) {
    struct shell shell = {.pid = getpid()};
    struct input input = {.descriptor = STDIN_FILENO};
    const char *no_color = getenv("NO_COLOR");
    colours = no_color == NULL || *no_color == '\0';

    int at = 1;
    for (; at < argc && argv[at][0] == '-'; at++) {
        if (strcmp(argv[at], "--help") == 0) {
            dprintf(STDOUT_FILENO, "%s", help);
            return 0;
        }
        if (strcmp(argv[at], "--trace") == 0) {
            start_trace();
        } else if (strcmp(argv[at], "--no-color") == 0) {
            colours = false;
        } else if (strcmp(argv[at], "-c") == 0 && at + 1 < argc) {
            input.line = argv[++at];
        } else {
            return usage_error(strcmp(argv[at], "-c") == 0 ? "there is no line after " : "unknown option: ",
                               argv[at]);
        }
    }
    if (at < argc && input.line == NULL) {
        set_complaint_name(argv[at]);
        input.descriptor = open(argv[at], O_RDONLY);
        if (input.descriptor >= 0)
            input.descriptor = move_out_of_reach(input.descriptor);
        if (input.descriptor < 0)
            return usage_error("cannot open ", argv[at]);
        at++;
    }
    if (at < argc)
        return usage_error("too many arguments, from ", argv[at]);

    signal(SIGCHLD, SIG_DFL); // if it came ignored, the system would throw away what waitpid() asks for
    char *folder = getcwd(NULL, 0);
    if (folder != NULL)
        setenv("PWD", folder, 1);
    free(folder);
    if (input.line == NULL && input.descriptor == STDIN_FILENO)
        shell.interactive = start_job_control();
    run_lines(&shell, &input);
    end_job_control();
    return shell.status;
}
