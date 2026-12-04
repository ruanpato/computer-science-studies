#include "measure.h"

#include <inttypes.h>
#include <omp.h>
#include <stdlib.h>
#include <string.h>

#include "input.h"
#include "launch.h"
#include "memory.h"
#include "scan.h"
#include "stats.h"

/* One way of doing the work in this process: which program, how many threads, and what it took. */
typedef struct {
    method method;
    int threads;
    uint64_t busiest;
    double *times;
} way;

/* The arrays of one problem. Those of the other one are NULL. */
typedef struct {
    size_t n;
    kernel kernel;
    double *a, *b, *c, *product; /* product is what c has to be */
    uint64_t *x, *y, *sums;      /* sums is what y has to be */
} arrays;

static void run_once(const arrays *d, way *w) {
    if (d->a == NULL) {
        if (w->method == SEQUENTIAL) {
            scan_sequential(d->n, d->x, d->y);
            w->busiest = d->n;
        } else {
            w->busiest = scan_openmp(w->threads, d->n, d->x, d->y).longest;
        }
    } else if (w->method == SEQUENTIAL) {
        w->busiest = multiply_sequential(d->kernel, d->n, d->a, d->b, d->c);
    } else if (w->method == OPENMP) {
        multiply_openmp(d->kernel, SCHEDULE_STATIC, w->threads, d->n, d->a, d->b, d->c, &w->busiest);
    } else {
        /* Who does how much changes from run to run: the even share stands for it. */
        uint64_t total =
            multiply_openmp(d->kernel, SCHEDULE_DYNAMIC, w->threads, d->n, d->a, d->b, d->c, NULL);
        w->busiest = (total + (uint64_t)w->threads - 1) / (uint64_t)w->threads;
    }
}

static bool is_right(const arrays *d) {
    return d->a == NULL ? same_words(d->n, d->y, d->sums) : same_doubles(d->n * d->n, d->c, d->product);
}

static measurement describe(const plan *p, const char *problem, const char *variant, method m, size_t n) {
    measurement r = {.method = m, .size = n, .workers = 1, .runs = p->runs};
    snprintf(r.study, sizeof r.study, "%s", p->study);
    snprintf(r.problem, sizeof r.problem, "%s", problem);
    snprintf(r.variant, sizeof r.variant, "%s", variant);
    return r;
}

/* Ends the threads of the program before and starts those of the next one. Otherwise they would be created
   while the clock runs, and idle threads that still spin would take time from the sequential program. */
static void gather_team(int threads) {
    omp_pause_resource_all(omp_pause_soft);
#pragma omp parallel num_threads(threads)
    {
#pragma omp barrier
    }
}

/* A clock that is too coarse may give zero for a tiny problem. */
static double at_least_a_nanosecond(double seconds) {
    return seconds > 1e-9 ? seconds : 1e-9;
}

/* Times the ways in turns: first each of them once, then each of them again, and so on. A moment in which the
   machine is busy with something else is then spread over all of them. */
static bool time_ways(const plan *p, const char *problem, const char *variant, const arrays *d, way *ways,
                      size_t count, measurements *all) {
    int wrong = 0;
    for (size_t w = 0; w < count; w++) {
        ways[w].times = allocate((size_t)p->runs, sizeof(double));
    }
    for (int run = -1; run < p->runs; run++) { /* run -1 warms up and is not counted */
        for (size_t w = 0; w < count; w++) {
            gather_team(ways[w].threads);
            double start = omp_get_wtime();
            run_once(d, &ways[w]);
            double seconds = omp_get_wtime() - start;
            if (run >= 0) {
                ways[w].times[run] = seconds;
            }
            wrong += !is_right(d);
        }
    }
    for (size_t w = 0; w < count; w++) {
        measurement r = describe(p, problem, variant, ways[w].method, d->n);
        r.workers = ways[w].threads;
        r.median = r.compute = at_least_a_nanosecond(median(ways[w].times, (size_t)p->runs));
        r.fastest = ways[w].times[0]; /* median sorted them */
        r.slowest = ways[w].times[p->runs - 1];
        r.busiest = ways[w].busiest;
        add_measurement(all, &r);
        free(ways[w].times);
    }
    if (wrong != 0) {
        fprintf(stderr, "speedup: results of %s that differ from the sequential one: %d\n", problem, wrong);
    }
    return wrong == 0;
}

static bool time_mpi(const plan *p, const char *problem, size_t n, int processes, measurements *all) {
    char size[24], runs[16], seed[24];
    snprintf(size, sizeof size, "%zu", n);
    snprintf(runs, sizeof runs, "%d", p->runs);
    snprintf(seed, sizeof seed, "%" PRIu64, p->seed);
    const char *const arguments[] = {problem,
                                     "--size",
                                     size,
                                     "--runs",
                                     runs,
                                     "--seed",
                                     seed,
                                     "--kernel",
                                     kernel_name(p->kernel),
                                     "--join",
                                     join_name(p->join),
                                     NULL};
    mpi_result result;
    if (!run_mpi(processes, arguments, &result)) {
        return false;
    }
    if (result.wrong != 0) {
        fprintf(stderr, "speedup: results of %s with %d processes that differ from the sequential one: %d\n",
                problem, processes, result.wrong);
        return false;
    }
    measurement r = describe(p, problem, result.variant, MPI, n);
    r.workers = processes;
    r.median = at_least_a_nanosecond(result.median);
    r.compute = at_least_a_nanosecond(result.compute);
    r.fastest = result.fastest;
    r.slowest = result.slowest;
    r.busiest = strcmp(problem, "join") == 0 ? result.total : result.busiest;
    add_measurement(all, &r);
    return true;
}

static bool time_mpi_list(const plan *p, const char *problem, size_t n, const int *workers, size_t count,
                          measurements *all) {
    for (size_t i = 0; i < count; i++) {
        if (p->progress) {
            fprintf(stderr, "%s, %s, size %zu: MPI with %d\n", p->study, problem, n, workers[i]);
        }
        if (!time_mpi(p, problem, n, workers[i], all)) {
            return false;
        }
    }
    return true;
}

static arrays matrices(const plan *p, size_t n) {
    arrays d = {.n = n, .kernel = p->kernel};
    d.a = allocate(n * n, sizeof *d.a);
    d.b = allocate(n * n, sizeof *d.b);
    d.c = allocate(n * n, sizeof *d.c);
    d.product = allocate(n * n, sizeof *d.product);
    fill_doubles(p->seed, n * n, d.a);
    fill_doubles(p->seed + 1, n * n, d.b);
    multiply_sequential(p->kernel, n, d.a, d.b, d.product);
    return d;
}

static arrays numbers(const plan *p, size_t n) {
    arrays d = {.n = n};
    d.x = allocate(n, sizeof *d.x);
    d.y = allocate(n, sizeof *d.y);
    d.sums = allocate(n, sizeof *d.sums);
    fill_words(p->seed, n, d.x);
    scan_sequential(n, d.x, d.sums);
    return d;
}

static void free_arrays(arrays *d) {
    free(d->a);
    free(d->b);
    free(d->c);
    free(d->product);
    free(d->x);
    free(d->y);
    free(d->sums);
}

bool measure_multiply(const plan *p, size_t n, const int *workers, size_t count, measurements *all) {
    if (p->progress) {
        fprintf(stderr, "%s, multiply, size %zu: sequential and OpenMP\n", p->study, n);
    }
    arrays d = matrices(p, n);
    way ways[1 + 2 * MAX_LIST] = {{.method = SEQUENTIAL, .threads = 1}};
    for (size_t i = 0; i < count; i++) {
        ways[1 + i] = (way){.method = OPENMP, .threads = workers[i]};
        ways[1 + count + i] = (way){.method = OPENMP_DYNAMIC, .threads = workers[i]};
    }
    bool good = time_ways(p, "multiply", kernel_name(p->kernel), &d, ways, 1 + 2 * count, all);
    free_arrays(&d);
    return good && time_mpi_list(p, "multiply", n, workers, count, all);
}

bool measure_scan(const plan *p, size_t n, const int *workers, size_t count, measurements *all) {
    if (p->progress) {
        fprintf(stderr, "%s, scan, size %zu: sequential and OpenMP\n", p->study, n);
    }
    arrays d = numbers(p, n);
    way ways[1 + MAX_LIST] = {{.method = SEQUENTIAL, .threads = 1}};
    for (size_t i = 0; i < count; i++) {
        ways[1 + i] = (way){.method = OPENMP, .threads = workers[i]};
    }
    bool good = time_ways(p, "scan", join_name(p->join), &d, ways, 1 + count, all);
    free_arrays(&d);
    return good && time_mpi_list(p, "scan", n, workers, count, all);
}

bool measure_kernels(const plan *p, size_t n, measurements *all) {
    bool good = true;
    for (kernel k = 0; k < KERNEL_COUNT; k++) {
        if (p->progress) {
            fprintf(stderr, "%s, multiply, size %zu: %s\n", p->study, n, kernel_name(k));
        }
        plan one = *p;
        one.kernel = k;
        arrays d = matrices(&one, n);
        way w = {.method = SEQUENTIAL, .threads = 1};
        good = time_ways(&one, "multiply", kernel_name(k), &d, &w, 1, all) && good;
        free_arrays(&d);
    }
    return good;
}

bool measure_join(const plan *p, int processes, measurements *all) {
    for (join how = 0; how < JOIN_COUNT; how++) {
        if (p->progress) {
            fprintf(stderr, "%s: %s with %d processes\n", p->study, join_name(how), processes);
        }
        plan one = *p;
        one.join = how;
        if (!time_mpi(&one, "join", 0, processes, all)) {
            return false;
        }
    }
    return true;
}

/* The rest of the first line of a file that starts with `name`, or an empty text. */
static void read_line(const char *path, const char *name, char *text, size_t size) {
    char line[256];
    text[0] = '\0';
    FILE *in = fopen(path, "r");
    while (in != NULL && text[0] == '\0' && fgets(line, sizeof line, in) != NULL) {
        if (strncmp(line, name, strlen(name)) == 0) {
            line[strcspn(line, "\n")] = '\0';
            snprintf(text, size, "%s", line + strlen(name));
        }
    }
    if (in != NULL) {
        fclose(in);
    }
}

void describe_machine(char *text, size_t size) {
    char model[100];
    char load[100];
    read_line("/proc/cpuinfo", "model name\t: ", model, sizeof model); /* on Linux, on most processors */
    read_line("/proc/loadavg", "", load, sizeof load);
    load[strcspn(load, " ")] = '\0'; /* the average of the last minute */
    snprintf(text, size, "%s%s%d logical processors%s%s", model, model[0] == '\0' ? "" : ", ",
             omp_get_num_procs(), load[0] == '\0' ? "" : ", load average at the start ", load);
}
