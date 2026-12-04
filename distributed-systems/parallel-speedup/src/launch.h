/* Starts speedup-mpi under mpirun and reads its result. */
#ifndef LAUNCH_H
#define LAUNCH_H

#include <stdbool.h>

#include "mpi_result.h"

/* Remembers where this program is, because speedup-mpi is in the same folder. */
void set_program_path(const char *argv0);

/* Runs `mpirun -n processes speedup-mpi arguments...`; arguments ends with NULL. Returns false, after a
   message, if it did not start, failed, or printed something else. A result that is wrong is not a failure
   here: r->wrong says it. */
bool run_mpi(int processes, const char *const *arguments, mpi_result *r);

#endif
