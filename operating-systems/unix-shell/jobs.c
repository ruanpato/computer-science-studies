#define _DEFAULT_SOURCE // WCOREDUMP() and strsignal()
#include "jobs.h"
#include "support.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/select.h>
#include <sys/wait.h>
#include <termios.h>
#include <unistd.h>

static struct job **jobs;
static int job_count;
static int last_number; // of the job that went last to the background

// ---------------------------------------------------------------- the terminal and the signals

static int terminal = -1; // a descriptor of its own, which no redirection changes
static struct termios terminal_modes;
static pid_t group_before;

// What the keys send, and what a process outside the foreground gets when it touches the terminal. The shell
// ignores them, or the first Ctrl-Z would stop it.
static const int ignored_signals[] = {SIGQUIT, SIGTSTP, SIGTTIN, SIGTTOU, SIGTERM};
#define IGNORED_COUNT ((int)(sizeof ignored_signals / sizeof *ignored_signals))
static struct sigaction actions_before[IGNORED_COUNT], interrupt_before, child_before;
static sigset_t mask_before, mask_while_waiting;
static volatile sig_atomic_t interrupt_arrived;

static void note_interrupt(int number) {
    (void)number;
    interrupt_arrived = 1;
}

static void wake_up(int number) {
    (void)number; // the signal only ends sigsuspend()
}

static void set_action(int number, void (*handler)(int), struct sigaction *before) {
    struct sigaction action = {.sa_handler = handler};
    sigemptyset(&action.sa_mask);
    sigaction(number, &action, before);
}

bool start_job_control(void) {
    if (!isatty(STDIN_FILENO) || !isatty(STDERR_FILENO))
        return false;
    terminal = fcntl(STDERR_FILENO, F_DUPFD_CLOEXEC, 10);
    if (terminal < 0 || tcgetattr(terminal, &terminal_modes) < 0)
        return false;
    // Started in the background: this stops the shell until somebody brings it to the foreground.
    while ((group_before = tcgetpgrp(terminal)) != getpgrp() && group_before > 0)
        kill(0, SIGTTIN);
    if (group_before < 0)
        return false;

    for (int i = 0; i < IGNORED_COUNT; i++)
        set_action(ignored_signals[i], SIG_IGN, &actions_before[i]);
    // Both are blocked, and arrive only inside pselect() and sigsuspend().
    sigset_t blocked;
    sigemptyset(&blocked);
    sigaddset(&blocked, SIGINT);
    sigaddset(&blocked, SIGCHLD);
    sigprocmask(SIG_BLOCK, &blocked, &mask_before);
    mask_while_waiting = mask_before;
    sigdelset(&mask_while_waiting, SIGINT);
    sigdelset(&mask_while_waiting, SIGCHLD);
    set_action(SIGINT, note_interrupt, &interrupt_before);
    set_action(SIGCHLD, wake_up, &child_before);

    setpgid(0, 0); // fails when the shell leads its session, and then it already has a group of its own
    give_terminal_to(getpgrp());
    return true;
}

void end_job_control(void) {
    if (terminal >= 0)
        give_terminal_to(group_before);
}

void restore_signals(void) {
    if (terminal < 0)
        return;
    for (int i = 0; i < IGNORED_COUNT; i++)
        sigaction(ignored_signals[i], &actions_before[i], NULL);
    sigaction(SIGINT, &interrupt_before, NULL);
    sigaction(SIGCHLD, &child_before, NULL);
    sigprocmask(SIG_SETMASK, &mask_before, NULL);
}

void give_terminal_to(pid_t group) {
    tcsetpgrp(terminal, group);
}

static bool take_interrupt(void) {
    bool arrived = interrupt_arrived;
    interrupt_arrived = 0;
    return arrived;
}

bool wait_for_input(int descriptor) {
    for (;;) {
        fd_set ready;
        FD_ZERO(&ready);
        FD_SET(descriptor, &ready);
        int count = pselect(descriptor + 1, &ready, NULL, NULL, NULL, &mask_while_waiting);
        if (take_interrupt())
            return false;
        if (count > 0 || (count < 0 && errno != EINTR))
            return true;
    }
}

// ---------------------------------------------------------------- the list of jobs

struct job *add_job(const char *source) {
    struct job *job = resize(NULL, 1, sizeof *job);
    *job = (struct job){.reported = RUNNING};
    struct text copy = {0};
    add_string(&copy, source);
    job->source = take_characters(&copy);
    jobs = make_room(jobs, job_count, sizeof *jobs);
    jobs[job_count++] = job;
    return job;
}

void add_process(struct job *job, pid_t pid, int number) {
    job->processes = make_room(job->processes, job->count, sizeof *job->processes);
    job->processes[job->count++] = (struct process){.pid = pid, .number = number, .state = RUNNING};
}

void remove_job(struct job *job) {
    int at = 0;
    while (jobs[at] != job)
        at++;
    memmove(&jobs[at], &jobs[at + 1], (size_t)(job_count - at - 1) * sizeof *jobs);
    job_count--;
    free(job->processes);
    free(job->source);
    free(job);
    if (job_count == 0) {
        free(jobs);
        jobs = NULL;
    }
}

void forget_jobs(void) {
    while (job_count > 0)
        remove_job(jobs[job_count - 1]);
}

struct job *find_job(int number) {
    for (int i = 0; i < job_count; i++)
        if (jobs[i]->number != 0 && jobs[i]->number == (number != 0 ? number : last_number))
            return jobs[i];
    if (number != 0)
        return NULL;
    for (int i = job_count - 1; i >= 0; i--)
        if (jobs[i]->number != 0)
            return jobs[i];
    return NULL;
}

struct job *find_job_of(pid_t pid) {
    for (int i = 0; i < job_count; i++)
        for (int j = 0; j < jobs[i]->count; j++)
            if (jobs[i]->processes[j].pid == pid)
                return jobs[i];
    return NULL;
}

struct job *first_running_job(void) {
    for (int i = 0; i < job_count; i++)
        if (jobs[i]->number != 0 && job_state(jobs[i]) == RUNNING)
            return jobs[i];
    return NULL;
}

bool any_job_stopped(void) {
    for (int i = 0; i < job_count; i++)
        if (job_state(jobs[i]) == STOPPED)
            return true;
    return false;
}

enum job_state job_state(const struct job *job) {
    enum job_state state = FINISHED;
    for (int i = 0; i < job->count; i++) {
        if (job->processes[i].state == RUNNING)
            return RUNNING;
        if (job->processes[i].state == STOPPED)
            state = STOPPED;
    }
    return state;
}

int job_status(const struct job *job) {
    int status = job->processes[job->count - 1].status;
    if (WIFSTOPPED(status))
        return 128 + WSTOPSIG(status);
    return WIFSIGNALED(status) ? 128 + WTERMSIG(status) : WEXITSTATUS(status);
}

// ---------------------------------------------------------------- waiting

static void describe_status(int status, char *description, size_t size) {
    if (WIFSIGNALED(status))
        snprintf(description, size, "%s%s", strsignal(WTERMSIG(status)),
                 WCOREDUMP(status) ? " (core dumped)" : "");
    else if (WEXITSTATUS(status) != 0)
        snprintf(description, size, "Done(%d)", WEXITSTATUS(status));
    else
        snprintf(description, size, "Done");
}

static void record_change(pid_t pid, int status) {
    struct job *job = find_job_of(pid);
    if (job == NULL)
        return; // a child that the shell inherited, and knows nothing about
    for (int i = 0; i < job->count; i++) {
        if (job->processes[i].pid != pid)
            continue;
        job->processes[i].state = WIFSTOPPED(status) ? STOPPED : FINISHED;
        job->processes[i].status = status;
        int number = job->processes[i].number;
        if (WIFEXITED(status))
            trace("waitpid() says that process %d exited with %d", number, WEXITSTATUS(status));
        else if (WIFSTOPPED(status))
            trace("waitpid() says that signal %d stopped process %d", WSTOPSIG(status), number);
        else
            trace("waitpid() says that signal %d ended process %d", WTERMSIG(status), number);
    }
}

// A shell without job control does not know what to do with a stopped job, so it waits for its end.
static int wait_options(const struct shell *shell) {
    return shell->interactive ? WUNTRACED : 0;
}

void collect_changes(struct shell *shell) {
    int status;
    pid_t pid;
    while ((pid = waitpid(-1, &status, WNOHANG | wait_options(shell))) > 0)
        record_change(pid, status);
}

// Nobody to wait for, and the job still has processes: their statuses are lost.
static void give_up(struct job *job) {
    for (int i = 0; i < job->count; i++)
        job->processes[i].state = FINISHED;
}

static void wait_while_running(struct shell *shell, struct job *job) {
    while (job_state(job) == RUNNING) {
        int status;
        pid_t pid = waitpid(-1, &status, wait_options(shell));
        if (pid > 0)
            record_change(pid, status);
        else if (errno != EINTR)
            give_up(job);
    }
}

// Says that a signal ended a process, unless it is one of the two that mean nothing wrong: Ctrl-C, and a pipe
// that nobody reads any more.
static void report_signals(const struct job *job) {
    char description[80];
    for (int i = 0; i < job->count; i++) {
        int status = job->processes[i].status;
        if (!WIFSIGNALED(status) || WTERMSIG(status) == SIGINT || WTERMSIG(status) == SIGPIPE)
            continue;
        describe_status(status, description, sizeof description);
        dprintf(STDERR_FILENO, "%s\n", description);
    }
}

int wait_in_foreground(struct shell *shell, struct job *job) {
    wait_while_running(shell, job);
    int status = job_status(job);
    if (shell->interactive) {
        give_terminal_to(getpgrp());
        // A program that ended by itself may have changed the terminal on purpose, as stty does. One that was
        // stopped or killed had no time to put it back as it was.
        if (WIFEXITED(job->processes[job->count - 1].status))
            tcgetattr(terminal, &terminal_modes);
        else
            tcsetattr(terminal, TCSADRAIN, &terminal_modes);
    }
    if (job_state(job) == STOPPED) {
        leave_in_background(shell, job);
        dprintf(STDERR_FILENO, "\n");
        return status;
    }
    int last = job->processes[job->count - 1].status;
    if (shell->interactive && WIFSIGNALED(last) && WTERMSIG(last) == SIGINT) {
        dprintf(STDERR_FILENO, "\n");
        shell->interrupted = true;
    }
    report_signals(job);
    remove_job(job);
    return status;
}

bool wait_in_background(struct shell *shell, struct job *job) {
    if (shell->interactive) {
        while (job_state(job) == RUNNING) {
            collect_changes(shell);
            if (job_state(job) != RUNNING)
                break;
            sigsuspend(&mask_while_waiting);
            if (take_interrupt()) {
                dprintf(STDERR_FILENO, "\n");
                shell->interrupted = true;
                return false;
            }
        }
    } else {
        wait_while_running(shell, job);
        if (job->reported != FINISHED)
            report_signals(job);
        job->reported = FINISHED;
    }
    return true;
}

void leave_in_background(struct shell *shell, struct job *job) {
    if (job->number == 0) {
        int highest = 0;
        for (int i = 0; i < job_count; i++)
            if (jobs[i]->number > highest)
                highest = jobs[i]->number;
        job->number = highest + 1;
    }
    last_number = job->number;
    if (shell->interactive && job_state(job) == RUNNING)
        dprintf(STDERR_FILENO, "[%d] %ld\n", job->number, (long)job->processes[job->count - 1].pid);
}

void continue_job(struct job *job) {
    for (int i = 0; i < job->count; i++)
        if (job->processes[i].state == STOPPED)
            job->processes[i].state = RUNNING;
    job->reported = RUNNING;
    kill(-job->group, SIGCONT);
}

// ---------------------------------------------------------------- telling the user

static void print_job(int descriptor, const struct job *job) {
    char description[80] = "Running";
    if (job_state(job) == STOPPED)
        snprintf(description, sizeof description, "Stopped");
    else if (job_state(job) == FINISHED)
        describe_status(job->processes[job->count - 1].status, description, sizeof description);
    dprintf(descriptor, "[%d] %c %-12s %s\n", job->number, job == find_job(0) ? '+' : ' ', description,
            job->source);
}

static void print_jobs(struct shell *shell, int descriptor, bool only_changes) {
    collect_changes(shell);
    for (int i = 0; i < job_count; i++) {
        struct job *job = jobs[i];
        enum job_state state = job_state(job);
        if (job->number == 0 || (only_changes && state == job->reported))
            continue;
        print_job(descriptor, job);
        job->reported = state;
    }
    for (int i = job_count - 1; i >= 0; i--)
        if (jobs[i]->number != 0 && jobs[i]->reported == FINISHED)
            remove_job(jobs[i]);
}

void report_changes(struct shell *shell) {
    print_jobs(shell, STDERR_FILENO, true);
}

void list_jobs(struct shell *shell) {
    print_jobs(shell, STDOUT_FILENO, false);
}
