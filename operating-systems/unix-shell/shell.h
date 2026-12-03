// The state of the shell that its parts share.
#ifndef SHELL_H
#define SHELL_H
#include <stdbool.h>
#include <sys/types.h>

struct shell {
    int status;            // of the last command: $?
    pid_t pid;             // of the shell, also in its children: $$
    pid_t last_background; // 0 when there is none: $!
    bool interactive;      // it has a terminal, shows a prompt and controls jobs
    bool leaving;          // exit was called, or a script cannot go on
    bool interrupted;      // Ctrl-C ended a command, so the rest of the line does not run
    int started;           // how many processes it started, to name them in the trace
};

#endif
