// The commands that the shell runs by itself. cd, exit and export change the process they run in, and fg, bg,
// jobs and wait need the list of jobs of the shell: none of them would work as another program.
#ifndef BUILTINS_H
#define BUILTINS_H
#include "expand.h"
#include "shell.h"

struct builtin {
    const char *name;
    int (*run)(struct shell *shell, const struct arguments *arguments); // returns the status
    bool ends_scripts; // a wrong use of it ends a shell that is not interactive, as sh does
};

// NULL when no built-in has the name.
const struct builtin *find_builtin(const char *name);

#endif
