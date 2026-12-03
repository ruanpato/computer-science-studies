#define _DEFAULT_SOURCE // setenv() and dprintf()
#include "builtins.h"
#include "jobs.h"
#include "parse.h"
#include "support.h"
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define WRONG_USE 2
#define UNKNOWN_PROCESS 127
#define INTERRUPTED 130

// sh does not go on with a script after a wrong use of some of its built-ins.
static int end_script(struct shell *shell) {
    if (!shell->interactive)
        shell->leaving = true;
    return WRONG_USE;
}

static bool parse_number(const char *text, int *number) {
    char *end;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (*text < '0' || *text > '9' || *end != '\0' || errno != 0 || value > INT_MAX)
        return false;
    *number = (int)value;
    return true;
}

// ---------------------------------------------------------------- cd and exit

static int change_folder(struct shell *shell, const struct arguments *arguments) {
    (void)shell;
    const char *target = arguments->count > 1 ? arguments->values[1] : getenv("HOME");
    bool back = target != NULL && strcmp(target, "-") == 0;
    if (back)
        target = getenv("OLDPWD");
    if (target == NULL || *target == '\0')
        return 0;
    if (!back && *target == '-') {
        complain("cd: not supported: the option %s", target);
        return WRONG_USE;
    }
    if (chdir(target) < 0) {
        complain("cd: can't cd to %s", target);
        return WRONG_USE;
    }
    const char *before = getenv("PWD");
    if (before != NULL)
        setenv("OLDPWD", before, 1);
    char *now = getcwd(NULL, 0);
    if (now != NULL)
        setenv("PWD", now, 1);
    if (back && now != NULL)
        dprintf(STDOUT_FILENO, "%s\n", now);
    free(now);
    return 0;
}

static int leave(struct shell *shell, const struct arguments *arguments) {
    int status = shell->status;
    if (arguments->count > 1 && !parse_number(arguments->values[1], &status)) {
        complain("exit: Illegal number: %s", arguments->values[1]);
        return end_script(shell);
    }
    shell->leaving = true;
    return status & 0xff; // what the system keeps of it
}

// ---------------------------------------------------------------- the environment

// sh gives these a meaning of their own.
static bool is_special_variable(const char *name) {
    static const char *const special[] = {"IFS", "PS1", "PS2", "PS4", "PPID", "OPTIND", "OPTARG", "LINENO"};
    for (size_t i = 0; i < sizeof special / sizeof *special; i++)
        if (strcmp(special[i], name) == 0)
            return true;
    return false;
}

// Every variable of this shell is in its environment, so a name without a value has nothing to change.
static int export_variables(struct shell *shell, const struct arguments *arguments) {
    if (arguments->count == 1) {
        complain("export: not supported: the list of variables; the program env shows it");
        return end_script(shell);
    }
    for (int i = 1; i < arguments->count; i++) {
        char *name = arguments->values[i];
        char *equals = strchr(name, '=');
        if (equals != NULL)
            *equals = '\0';
        int length = name_length(name);
        if (length == 0 || name[length] != '\0') {
            complain("export: %s: bad variable name", name);
            return end_script(shell);
        }
        if (is_special_variable(name)) {
            complain("export: not supported: the variable %s", name);
            return end_script(shell);
        }
        if (equals != NULL)
            setenv(name, equals + 1, 1);
    }
    return 0;
}

static int unset_variables(struct shell *shell, const struct arguments *arguments) {
    for (int i = 1; i < arguments->count; i++) {
        const char *name = arguments->values[i];
        int length = name_length(name);
        if (length == 0 || name[length] != '\0') {
            complain("unset: %s: bad variable name", name);
            return end_script(shell);
        }
        unsetenv(name);
    }
    return 0;
}

// ---------------------------------------------------------------- jobs

// The job that "%2" or the number of a process names. When there is none, *status is what to return.
static struct job *named_job(const char *command, const char *name, int *status) {
    *status = WRONG_USE;
    int number;
    if (*name == '%') {
        struct job *job = parse_number(name + 1, &number) && number > 0 ? find_job(number) : NULL;
        if (job == NULL)
            complain("%s: No such job: %s", command, name);
        return job;
    }
    if (!parse_number(name, &number)) {
        complain("%s: Illegal number: %s", command, name);
        return NULL;
    }
    *status = UNKNOWN_PROCESS;
    return find_job_of(number);
}

static int show_jobs(struct shell *shell, const struct arguments *arguments) {
    (void)arguments;
    list_jobs(shell);
    return 0;
}

static struct job *job_to_continue(struct shell *shell, const struct arguments *arguments, int *status) {
    const char *command = arguments->values[0];
    *status = WRONG_USE;
    if (!shell->interactive) {
        complain("%s: there is no job control without a terminal", command);
        return NULL;
    }
    if (arguments->count > 1)
        return named_job(command, arguments->values[1], status);
    struct job *job = find_job(0);
    if (job == NULL)
        complain("%s: No current job", command);
    return job;
}

static int bring_to_foreground(struct shell *shell, const struct arguments *arguments) {
    int status;
    struct job *job = job_to_continue(shell, arguments, &status);
    if (job == NULL)
        return status;
    dprintf(STDOUT_FILENO, "%s\n", job->source);
    give_terminal_to(job->group);
    continue_job(job);
    return wait_in_foreground(shell, job);
}

static int continue_in_background(struct shell *shell, const struct arguments *arguments) {
    int status;
    struct job *job = job_to_continue(shell, arguments, &status);
    if (job == NULL)
        return status;
    continue_job(job);
    leave_in_background(shell, job);
    return 0;
}

static int wait_for_jobs(struct shell *shell, const struct arguments *arguments) {
    if (arguments->count == 1) {
        struct job *job;
        while ((job = first_running_job()) != NULL)
            if (!wait_in_background(shell, job))
                return INTERRUPTED;
        return 0;
    }
    int status = 0;
    for (int i = 1; i < arguments->count; i++) {
        struct job *job = named_job(arguments->values[0], arguments->values[i], &status);
        if (job == NULL)
            continue;
        if (!wait_in_background(shell, job))
            return INTERRUPTED;
        status = job_status(job);
    }
    return status;
}

// ---------------------------------------------------------------- the table

// What sh has and this shell does not. No program has these names, and "not found" would say little.
static int refuse(struct shell *shell, const struct arguments *arguments) {
    complain("%s: not supported: this built-in of sh", arguments->values[0]);
    return end_script(shell);
}

static const char *const refused[] = {".",      "alias",   "break",   "command", "continue", "eval",
                                      "exec",   "getopts", "hash",    "local",   "read",     "readonly",
                                      "return", "set",     "shift",   "times",   "trap",     "type",
                                      "ulimit", "umask",   "unalias", ":"};
static const struct builtin refusal = {"", refuse, true};

static const struct builtin builtins[] = {
    {"cd", change_folder, false},          {"exit", leave, true},          {"export", export_variables, true},
    {"unset", unset_variables, true},      {"jobs", show_jobs, false},     {"fg", bring_to_foreground, false},
    {"bg", continue_in_background, false}, {"wait", wait_for_jobs, false},
};

const struct builtin *find_builtin(const char *name) {
    for (size_t i = 0; i < sizeof builtins / sizeof *builtins; i++)
        if (strcmp(builtins[i].name, name) == 0)
            return &builtins[i];
    for (size_t i = 0; i < sizeof refused / sizeof *refused; i++)
        if (strcmp(refused[i], name) == 0)
            return &refusal;
    return NULL;
}
