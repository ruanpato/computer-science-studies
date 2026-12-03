// Runs what parse.h understood, with fork(), execvp(), pipe(), dup2() and waitpid().
#ifndef RUN_H
#define RUN_H
#include "parse.h"
#include "shell.h"

// Leaves the status of the last command in shell->status.
void run_program(struct shell *shell, const struct program *program);

#endif
