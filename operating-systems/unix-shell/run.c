#define _DEFAULT_SOURCE // F_DUPFD_CLOEXEC
#include "run.h"
#include "builtins.h"
#include "expand.h"
#include "jobs.h"
#include "support.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define CANNOT_REDIRECT 2
#define CANNOT_RUN 126
#define NOT_FOUND 127

// ---------------------------------------------------------------- redirections

static int open_target(enum redirection_kind kind, const char *file) {
    if (kind == READ_FILE) {
        int opened = open(file, O_RDONLY);
        if (opened < 0)
            complain("cannot open %s: %s", file, errno == ENOENT ? "No such file" : strerror(errno));
        else
            trace("open(\"%s\", O_RDONLY) gives %d", file, opened);
        return opened;
    }
    int end = kind == APPEND_FILE ? O_APPEND : O_TRUNC;
    int opened = open(file, O_WRONLY | O_CREAT | end, 0666);
    if (opened < 0)
        complain("cannot create %s: %s", file, errno == ENOENT ? "Directory nonexistent" : strerror(errno));
    else
        trace("open(\"%s\", O_WRONLY | O_CREAT | %s) gives %d", file,
              end == O_APPEND ? "O_APPEND" : "O_TRUNC", opened);
    return opened;
}

// Makes a descriptor the one that a program expects, and keeps no second copy of it.
static void move_descriptor(int from, int to) {
    if (from == to)
        return;
    dup2(from, to);
    close(from);
    trace("dup2(%d, %d), close(%d)", from, to, from);
}

static bool redirect(const struct shell *shell, const struct redirection *redirection) {
    if (redirection->kind == COPY_DESCRIPTOR) {
        int from = redirection->target[0] - '0';
        if (dup2(from, redirection->descriptor) < 0) {
            complain("%d: %s", from, strerror(errno));
            return false;
        }
        trace("dup2(%d, %d)", from, redirection->descriptor);
        return true;
    }
    char *file = expand_file_name(shell, redirection->target);
    int opened = open_target(redirection->kind, file);
    free(file);
    if (opened < 0)
        return false;
    move_descriptor(opened, redirection->descriptor);
    return true;
}

// From left to right, so that "> file 2>&1" sends both to the file, and "2>&1 > file" only the output.
static bool redirect_all(const struct shell *shell, const struct command *command) {
    for (int i = 0; i < command->redirection_count; i++)
        if (!redirect(shell, &command->redirections[i]))
            return false;
    return true;
}

// ---------------------------------------------------------------- in the shell itself

static bool expand_command(const struct shell *shell, const struct command *command,
                           struct arguments *arguments) {
    for (int i = 0; i < command->word_count; i++)
        if (!expand_word(shell, command->words[i], arguments))
            return false;
    return true;
}

// A built-in runs in the shell, and so do its redirections: the descriptors that they change are copied
// before, and put back afterwards. Without arguments, only the redirections happen.
static void run_in_shell(struct shell *shell, const struct command *command,
                         const struct arguments *arguments) {
    const struct builtin *builtin = arguments->count > 0 ? find_builtin(arguments->values[0]) : NULL;
    int *copies = resize(NULL, (size_t)command->redirection_count, sizeof *copies);
    bool copied = true;
    for (int i = 0; i < command->redirection_count; i++) {
        copies[i] = fcntl(command->redirections[i].descriptor, F_DUPFD_CLOEXEC, 10);
        if (copies[i] < 0 && errno != EBADF) { // EBADF: it is closed, and there is nothing to copy
            complain("cannot keep a copy of %d: %s", command->redirections[i].descriptor, strerror(errno));
            copied = false;
        }
    }

    if (copied && redirect_all(shell, command)) {
        shell->status = builtin != NULL ? builtin->run(shell, arguments) : 0;
    } else {
        shell->status = CANNOT_REDIRECT;
        if (builtin != NULL && builtin->ends_scripts && !shell->interactive)
            shell->leaving = true;
    }

    for (int i = command->redirection_count - 1; i >= 0; i--) {
        int descriptor = command->redirections[i].descriptor;
        if (copies[i] >= 0)
            move_descriptor(copies[i], descriptor);
        else if (copied)
            close(descriptor); // as it was before
    }
    free(copies);
}

// ---------------------------------------------------------------- in a child

// The last step of a child: it becomes the program, or ends.
static void run_in_child(struct shell *shell, const struct command *command) {
    struct arguments arguments = {0};
    set_complaint_line(command->line);
    if (!expand_command(shell, command, &arguments) || !redirect_all(shell, command))
        _exit(CANNOT_REDIRECT);
    if (arguments.count == 0)
        _exit(0);
    const char *name = arguments.values[0];
    const struct builtin *builtin = find_builtin(name);
    if (builtin != NULL) {
        trace("runs the built-in %s in this child", name);
        _exit(builtin->run(shell, &arguments));
    }
    trace("execvp(\"%s\")", name);
    execvp(name, arguments.values);
    bool absent = errno == ENOENT || errno == ENOTDIR;
    complain("%s: %s", name, absent ? "not found" : strerror(errno));
    _exit(absent ? NOT_FOUND : CANNOT_RUN);
}

// fork() for a process of a job. Returns 0 in the child, which is ready to go on, and the pid in the shell,
// or -1.
//
// With job control, the processes of a job form a group, and the terminal sends Ctrl-C to the group in the
// foreground. The parent and the child both call setpgid() and tcsetpgrp(): whoever runs first, the group
// exists and has the terminal before the program starts, and before the next process joins the group.
static pid_t start_process(struct shell *shell, struct job *job, bool background) {
    int number = ++shell->started;
    pid_t pid = fork();
    if (pid < 0) {
        complain("cannot start a process: %s", strerror(errno));
        return -1;
    }
    pid_t child = pid > 0 ? pid : getpid();
    if (shell->interactive) {
        if (job->group == 0)
            job->group = child;
        setpgid(child, job->group);
        if (!background)
            give_terminal_to(job->group);
    }
    if (pid > 0) {
        trace("fork() starts process %d", number);
        add_process(job, pid, number);
        return pid;
    }

    set_trace_process("process", number);
    restore_signals();
    if (background && !shell->interactive) {
        // Nobody can bring it to the foreground, so it must not die with Ctrl-C or take the input of the
        // shell.
        signal(SIGINT, SIG_IGN);
        signal(SIGQUIT, SIG_IGN);
        int nothing = job->count == 0 ? open("/dev/null", O_RDONLY) : -1;
        if (nothing >= 0)
            move_descriptor(nothing, STDIN_FILENO);
    }
    shell->interactive = false;
    return 0;
}

// ---------------------------------------------------------------- pipelines

static void close_end(int descriptor) {
    if (descriptor < 0)
        return;
    close(descriptor);
    trace("close(%d)", descriptor);
}

// Starts one process for each command, with a pipe from each one to the next. The pipes are made one at a
// time, and the shell closes each end as soon as a child has it: a reader sees the end of the file only when
// nobody, the shell included, has the writing end open.
static bool start_pipeline(struct shell *shell, const struct pipeline *pipeline, struct job *job,
                           bool background) {
    int input = -1; // the reading end of the pipe from the command before
    bool started = true;
    for (int i = 0; i < pipeline->count && started; i++) {
        int ends[2] = {-1, -1};
        if (i < pipeline->count - 1) {
            if (pipe(ends) < 0) {
                complain("cannot make a pipe: %s", strerror(errno));
                started = false;
                break;
            }
            trace("pipe() gives %d to read and %d to write", ends[0], ends[1]);
        }
        pid_t pid = start_process(shell, job, background);
        if (pid == 0) {
            close_end(ends[0]); // for the next command, not for this one
            if (input >= 0)
                move_descriptor(input, STDIN_FILENO);
            if (ends[1] >= 0)
                move_descriptor(ends[1], STDOUT_FILENO);
            run_in_child(shell, &pipeline->commands[i]);
        }
        started = pid > 0;
        close_end(input);
        close_end(ends[1]);
        input = ends[0];
    }
    close_end(input); // only when something failed: the last command has no pipe after it
    return started;
}

static void run_pipeline(struct shell *shell, const struct pipeline *pipeline, const char *source) {
    set_complaint_line(pipeline->commands[0].line);
    if (pipeline->count == 1) {
        struct arguments arguments = {0};
        bool expanded = expand_command(shell, &pipeline->commands[0], &arguments);
        bool external = expanded && arguments.count > 0 && find_builtin(arguments.values[0]) == NULL;
        if (!expanded)
            shell->status = CANNOT_REDIRECT;
        else if (!external)
            run_in_shell(shell, &pipeline->commands[0], &arguments);
        free_arguments(&arguments);
        if (!external)
            return;
    }
    struct job *job = add_job(source);
    bool started = start_pipeline(shell, pipeline, job, false);
    if (job->count > 0)
        shell->status = wait_in_foreground(shell, job);
    else
        remove_job(job);
    if (!started)
        shell->status = CANNOT_REDIRECT;
}

// ---------------------------------------------------------------- sequences

static void run_sequence(struct shell *shell, const struct sequence *sequence) {
    for (int i = 0; i < sequence->count && !shell->leaving && !shell->interrupted; i++) {
        const struct pipeline *pipeline = &sequence->pipelines[i];
        if ((pipeline->condition == AFTER_SUCCESS && shell->status != 0) ||
            (pipeline->condition == AFTER_FAILURE && shell->status == 0))
            continue;
        run_pipeline(shell, pipeline, sequence->source);
    }
}

// One pipeline goes to the background as it is. With "&&" or "||", somebody has to wait for each pipeline to
// know whether the next one runs: a child of the shell, which goes on as a shell without a terminal.
static void start_sequence(struct shell *shell, const struct sequence *sequence) {
    struct job *job = add_job(sequence->source);
    set_complaint_line(sequence->pipelines[0].commands[0].line);
    bool started;
    if (sequence->count == 1) {
        started = start_pipeline(shell, &sequence->pipelines[0], job, true);
    } else {
        pid_t pid = start_process(shell, job, true);
        if (pid == 0) {
            forget_jobs();
            run_sequence(shell, sequence);
            _exit(shell->status);
        }
        started = pid > 0;
    }
    shell->status = started ? 0 : CANNOT_REDIRECT;
    if (job->count == 0) {
        remove_job(job);
        return;
    }
    shell->last_background = job->processes[job->count - 1].pid;
    leave_in_background(shell, job);
}

void run_program(struct shell *shell, const struct program *program) {
    shell->interrupted = false;
    for (int i = 0; i < program->count && !shell->leaving && !shell->interrupted; i++) {
        if (program->sequences[i].background)
            start_sequence(shell, &program->sequences[i]);
        else
            run_sequence(shell, &program->sequences[i]);
    }
}
