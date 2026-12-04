/* The program that mpirun starts:
       mpirun -n 4 build/speedup-mpi multiply --size 512 --kernel blocked --runs 5
   Process 0 makes the input, times the parallel program, compares each result with that of the sequential
   loops and prints one line, which speedup reads. */
#include <mpi.h>
#include <stdlib.h>
#include <string.h>

#include "input.h"
#include "matrix_mpi.h"
#include "memory.h"
#include "mpi_result.h"
#include "options.h"
#include "scan_mpi.h"
#include "stats.h"

enum { JOINS_PER_RUN = 101 }; /* a join takes microseconds, so that many of them are timed */

static double whole(const mpi_work *w) {
    return w->distribute + w->compute + w->collect;
}

static int by_time(const void *x, const void *y) {
    double a = whole(x);
    double b = whole(y);
    return (a > b) - (a < b);
}

/* Fills the times of the result from those of the runs, and the phases from the run in the middle. */
static void summarise(mpi_work *runs, mpi_result *r) {
    qsort(runs, (size_t)r->runs, sizeof *runs, by_time);
    const mpi_work *middle = &runs[r->runs / 2];
    r->fastest = whole(&runs[0]);
    r->median = whole(middle);
    r->slowest = whole(&runs[r->runs - 1]);
    r->distribute = middle->distribute;
    r->compute = middle->compute;
    r->collect = middle->collect;
    r->total = middle->total;
    r->busiest = middle->busiest;
}

static void time_multiply(const options *o, int me, mpi_result *r) {
    size_t n = o->sizes[0];
    double *a = NULL, *b = NULL, *c = NULL, *expected = NULL;
    if (me == 0) {
        a = allocate(n * n, sizeof *a);
        b = allocate(n * n, sizeof *b);
        c = allocate(n * n, sizeof *c);
        expected = allocate(n * n, sizeof *expected);
        fill_doubles(o->seed, n * n, a);
        fill_doubles(o->seed + 1, n * n, b);
        multiply_sequential(o->kernel, n, a, b, expected);
    }
    mpi_work *runs = allocate((size_t)r->runs, sizeof *runs);
    for (int run = -1; run < r->runs; run++) { /* run -1 warms up and is not counted */
        mpi_work w = multiply_mpi(MPI_COMM_WORLD, o->kernel, n, a, b, c);
        if (run >= 0) {
            runs[run] = w;
        }
        r->wrong += me == 0 && !same_doubles(n * n, c, expected);
    }
    summarise(runs, r);
    strcpy(r->variant, kernel_name(o->kernel));
    free(runs);
    free(expected);
    free(c);
    free(b);
    free(a);
}

static void time_scan(const options *o, int me, mpi_result *r) {
    size_t n = o->sizes[0];
    uint64_t *x = NULL, *y = NULL, *expected = NULL;
    if (me == 0) {
        x = allocate(n, sizeof *x);
        y = allocate(n, sizeof *y);
        expected = allocate(n, sizeof *expected);
        fill_words(o->seed, n, x);
        scan_sequential(n, x, expected);
    }
    mpi_work *runs = allocate((size_t)r->runs, sizeof *runs);
    for (int run = -1; run < r->runs; run++) {
        mpi_work w = scan_mpi(MPI_COMM_WORLD, o->join, n, x, y);
        if (run >= 0) {
            runs[run] = w;
        }
        r->wrong += me == 0 && !same_words(n, y, expected);
    }
    summarise(runs, r);
    strcpy(r->variant, join_name(o->join));
    free(runs);
    free(expected);
    free(y);
    free(x);
}

/* The scan with one number for each process, alone. The time of one is that of its slowest process. */
static void time_join(const options *o, int me, mpi_result *r) {
    size_t count = (size_t)r->runs * JOINS_PER_RUN;
    double *times = allocate(count, sizeof *times);
    uint64_t expected = 0;
    for (int p = 0; p <= me; p++) {
        expected += random_word(o->seed, (uint64_t)p);
    }
    uint64_t messages = 0;
    int wrong = 0;
    for (size_t i = 0; i < count; i++) {
        MPI_Barrier(MPI_COMM_WORLD);
        double start = MPI_Wtime();
        uint64_t sum = join_scan(MPI_COMM_WORLD, o->join, random_word(o->seed, (uint64_t)me), &messages);
        double mine = MPI_Wtime() - start;
        MPI_Allreduce(&mine, &times[i], 1, MPI_DOUBLE, MPI_MAX, MPI_COMM_WORLD);
        wrong += sum != expected;
    }
    MPI_Allreduce(&messages, &r->total, 1, MPI_UINT64_T, MPI_SUM, MPI_COMM_WORLD);
    r->total /= count;
    MPI_Allreduce(&wrong, &r->wrong, 1, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
    r->median = median(times, count); /* which sorts them */
    r->fastest = times[0];
    r->slowest = times[count - 1];
    r->compute = r->median;
    strcpy(r->variant, join_name(o->join));
    free(times);
}

static int run(int argc, char **argv, int me, int processes) {
    static const char *const usage =
        "usage: mpirun -n PROCESSES speedup-mpi multiply|scan|join [--size N] [--runs R] [--seed S]\n"
        "                                       [--kernel textbook|rows|blocked] [--join "
        "chain|doubling|library]\n";
    options o;
    bool known = argc > 1 && (strcmp(argv[1], "multiply") == 0 || strcmp(argv[1], "scan") == 0 ||
                              strcmp(argv[1], "join") == 0);
    if (me != 0) {
        /* Process 0 reads the same command line and says what is wrong with it. */
        if (!known || freopen("/dev/null", "w", stderr) == NULL) {
            return 2;
        }
    }
    if (!known) {
        fputs(usage, stderr);
        return 2;
    }
    if (!read_options(argc, argv, 2, "--size --runs --seed --kernel --join", false, &o)) {
        return 2;
    }
    if (o.help) {
        if (me == 0) {
            fputs(usage, stdout);
        }
        return 0;
    }
    if (o.size_count == 0) {
        o.sizes[0] = strcmp(argv[1], "multiply") == 0 ? 256 : 1 << 20;
    }
    mpi_result r = {.size = o.sizes[0], .processes = processes, .runs = o.runs == 0 ? 5 : o.runs};
    snprintf(r.problem, sizeof r.problem, "%s", argv[1]);
    if (strcmp(argv[1], "multiply") == 0) {
        if (o.sizes[0] > MAX_MATRIX) {
            fprintf(stderr, "speedup: the side of a matrix is at most %d\n", MAX_MATRIX);
            return 2;
        }
        time_multiply(&o, me, &r);
    } else if (strcmp(argv[1], "scan") == 0) {
        time_scan(&o, me, &r);
    } else {
        time_join(&o, me, &r);
    }
    if (me == 0) {
        print_mpi_result(stdout, &r);
        return r.wrong == 0 ? 0 : 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int me, processes;
    MPI_Comm_rank(MPI_COMM_WORLD, &me);
    MPI_Comm_size(MPI_COMM_WORLD, &processes);
    int status = run(argc, argv, me, processes);
    MPI_Finalize();
    /* Process 0 speaks for all. With Open MPI 5.0.7, mpirun hangs now and then when several processes end
       with an error. */
    return me == 0 ? status : 0;
}
