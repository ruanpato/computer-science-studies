// The processes that the shell started and has not reported yet, one job for each pipeline, and who has the
// terminal. A child that ended stays in the system as a zombie until its parent asks for its status, so every
// process started goes in here and is waited for.
#ifndef JOBS_H
#define JOBS_H
#include "shell.h"

enum job_state { RUNNING, STOPPED, FINISHED };

struct process {
    pid_t pid;
    int number; // counting from the first that the shell started, for the trace
    enum job_state state;
    int status; // as waitpid() gives it
};

struct job {
    int number;  // the one after "%", or 0 while it was never in the background
    pid_t group; // of processes, led by the first; 0 without job control
    struct process *processes;
    int count;
    char *source;
    enum job_state reported; // the last state that the user was told of
};

// When standard input and the standard error are a terminal, takes it, and returns true: the shell is
// interactive.
bool start_job_control(void);
// Gives the terminal back to who had it before.
void end_job_control(void);

// For a child, before anything else: the signals and the mask go back to what the shell received.
void restore_signals(void);
void give_terminal_to(pid_t group);

struct job *add_job(const char *source);
void add_process(struct job *job, pid_t pid, int number);
void remove_job(struct job *job);
// For a child that goes on as a shell: the jobs of its parent are not its own.
void forget_jobs(void);

enum job_state job_state(const struct job *job);
// What $? becomes: the status of the last process, or 128 and the number of the signal that ended or stopped
// it.
int job_status(const struct job *job);

// Waits for a job that has the terminal until it ends or stops, takes the terminal back, and returns its
// status. The job is removed if it ended.
int wait_in_foreground(struct shell *shell, struct job *job);

// Waits for a job in the background. Ctrl-C ends the wait, and then it returns false.
bool wait_in_background(struct shell *shell, struct job *job);

// Puts a job in the background, or continues a stopped one.
void leave_in_background(struct shell *shell, struct job *job);
void continue_job(struct job *job);

// Asks for the status of whoever changed, without waiting.
void collect_changes(struct shell *shell);
// Says which jobs in the background ended or stopped since the last call, and removes those that ended.
void report_changes(struct shell *shell);
// One line for each job, on standard output.
void list_jobs(struct shell *shell);

// The job with a number, the last one to go to the background when it is 0, or the one with a process. NULL
// when there is none.
struct job *find_job(int number);
struct job *find_job_of(pid_t pid);
// The first job in the background that is running, or NULL.
struct job *first_running_job(void);
bool any_job_stopped(void);

// Ctrl-C while the shell waits for a line: pselect() lets the signal in only during the wait, so it cannot
// come right before the shell goes to sleep and be missed. Returns false when Ctrl-C was typed.
bool wait_for_input(int descriptor);

#endif
