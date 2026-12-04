/* The command line of both programs. */
#ifndef OPTIONS_H
#define OPTIONS_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#include "join.h"
#include "matrix.h"

enum { MAX_LIST = 16, MAX_WORKERS = 256, MAX_RUNS = 999 };

/* The largest problems. Their number of elements fits in the int that MPI takes. */
enum { MAX_MATRIX = 8192, MAX_SCAN = 1 << 28 };

typedef struct {
    size_t sizes[MAX_LIST]; /* --size 256,512 */
    size_t size_count;      /* 0: the default of the command */
    int workers[MAX_LIST];  /* --workers 1,2,4 */
    size_t worker_count;    /* 0: the default of the command */
    int runs;               /* --runs, odd; 0: the default of the command */
    uint64_t seed;          /* --seed */
    kernel kernel;          /* --kernel */
    join join;              /* --join */
    const char *out;        /* --out FOLDER */
    const char *file;       /* the argument without a flag */
    bool quick;             /* --quick */
    bool no_color;          /* --no-color */
    bool help;              /* --help */
} options;

/* Reads argv[first...]. `flags` names the flags of the command, as in "--size --runs"; --no-color and --help
   always work. Prints what is wrong to stderr, and returns false then. */
bool read_options(int argc, char **argv, int first, const char *flags, bool takes_file, options *o);

/* A size as people write it: 4194304 is "4Mi". The buffer has room for SIZE_TEXT characters. */
enum { SIZE_TEXT = 24 };
const char *size_text(size_t size, char *buffer);

#endif
