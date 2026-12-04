/* The command line: runs, times and compares the sequential programs, those with OpenMP and those with MPI.
   The latter are in speedup-mpi, which this program starts. */
#include <errno.h>
#include <math.h>
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include "launch.h"
#include "lessons.h"
#include "measure.h"
#include "measurement.h"
#include "options.h"
#include "report.h"

/* Exit statuses. */
enum { GOOD = 0, WRONG_RESULT = 1, MISTAKE = 2 };

static const char *const usage =
    "Matrix multiplication and prefix sum: sequential, with OpenMP and with MPI\n"
    "\n"
    "usage: speedup COMMAND [OPTIONS]\n"
    "\n"
    "  multiply     time the multiplication of two random matrices with several numbers of workers\n"
    "  scan         the same for the prefix sum of an array of random numbers\n"
    "  kernels      the three orders of the loops of the multiplication, in one thread\n"
    "  join         the step between the processes of the prefix sum: a chain, doubling and MPI_Scan\n"
    "  study        all of this for several sizes, also with more work for more workers; writes a table and "
    "charts\n"
    "  report FILE  the tables and charts of a study that was written before\n"
    "  explain      the parallel prefix sum of a few numbers, step by step\n"
    "  limits       what Amdahl's law and the counts of the additions allow\n"
    "  rounding     what a parallel prefix sum does to doubles\n"
    "\n"
    "  --size 512,1024         the side of the matrices, or the numbers of the array; 64Ki and 4Mi also "
    "work\n"
    "  --workers 1,2,4         how many threads, and how many processes\n"
    "  --runs 5                how many times each program runs, an odd number; the times are medians\n"
    "  --kernel blocked        the loops of the multiplication: textbook, rows or blocked\n"
    "  --join doubling         the step between the processes: chain, doubling or library\n"
    "  --seed 1                where the random input comes from\n"
    "  --out build/study       the folder of a study and of the charts of a report\n"
    "  --quick                 a study of small sizes, to see what it does\n"
    "  --no-color              no colours; the variable NO_COLOR does the same\n"
    "\n"
    "The exit status is 1 when a result is not that of the sequential program or a program does not run, and "
    "2 after a\n"
    "mistake in the command.\n";

static bool use_colours(const options *o) {
    const char *no_color = getenv("NO_COLOR");
    return !o->no_color && (no_color == NULL || *no_color == '\0') && isatty(STDOUT_FILENO);
}

/* The numbers of workers of `all` that the machine has processors for; the first one always. */
static size_t fitting_workers(const int *all, size_t count, int *chosen) {
    size_t kept = 0;
    for (size_t i = 0; i < count; i++) {
        if (i == 0 || all[i] <= omp_get_num_procs()) {
            chosen[kept++] = all[i];
        }
    }
    return kept;
}

static void default_workers(options *o) {
    static const int usual[] = {1, 2, 4, 8};
    if (o->worker_count == 0) {
        o->worker_count = fitting_workers(usual, sizeof usual / sizeof *usual, o->workers);
    }
}

static bool check_matrix_sizes(const options *o) {
    for (size_t i = 0; i < o->size_count; i++) {
        if (o->sizes[i] > MAX_MATRIX) {
            fprintf(stderr, "speedup: the side of a matrix is at most %d\n", MAX_MATRIX);
            return false;
        }
    }
    return true;
}

static const char *const all_right =
    "Every result of every run has the same bits as that of the sequential program.";

static int measure_command(const char *command, options *o) {
    bool multiply = strcmp(command, "multiply") == 0;
    bool kernels = strcmp(command, "kernels") == 0;
    bool joins = strcmp(command, "join") == 0;
    if ((multiply || kernels) && !check_matrix_sizes(o)) {
        return MISTAKE;
    }
    default_workers(o);
    if (o->size_count == 0) {
        o->sizes[0] = multiply || kernels ? 512 : 4 * 1024 * 1024;
        o->size_count = 1;
    }
    plan p = {.study = joins     ? "join"
                       : kernels ? "kernels"
                                 : "strong",
              .seed = o->seed,
              .runs = o->runs == 0 ? 5 : o->runs,
              .kernel = o->kernel,
              .join = o->join};
    measurements all = {0};
    bool good = true;
    describe_machine(all.machine, sizeof all.machine);
    if (joins) {
        for (size_t i = 0; good && i < o->worker_count; i++) {
            good = measure_join(&p, o->workers[i], &all);
        }
    }
    for (size_t i = 0; good && !joins && i < o->size_count; i++) {
        if (kernels) {
            good = measure_kernels(&p, o->sizes[i], &all);
        } else if (multiply) {
            good = measure_multiply(&p, o->sizes[i], o->workers, o->worker_count, &all);
        } else {
            good = measure_scan(&p, o->sizes[i], o->workers, o->worker_count, &all);
        }
    }
    if (good) {
        print_report(&all, use_colours(o));
        printf("\n%s\n", all_right);
    }
    free_measurements(&all);
    return good ? GOOD : WRONG_RESULT;
}

/* Creates a folder and those above it. */
static bool make_folder(const char *path) {
    char part[4096];
    if (snprintf(part, sizeof part, "%s", path) >= (int)sizeof part) {
        fprintf(stderr, "speedup: the name of the folder is too long\n");
        return false;
    }
    for (char *slash = strchr(part + 1, '/');; slash = strchr(slash + 1, '/')) {
        if (slash != NULL) {
            *slash = '\0';
        }
        if (mkdir(part, 0777) != 0 && errno != EEXIST) {
            fprintf(stderr, "speedup: cannot create %s: %s\n", part, strerror(errno));
            return false;
        }
        if (slash == NULL) {
            return true;
        }
        *slash = '/';
    }
}

/* What a study measures. */
typedef struct {
    size_t kernel_sizes[3], multiply_sizes[3], scan_sizes[3];
    size_t weak_multiply, weak_scan; /* for one worker */
    int runs;
} study_sizes;

static const study_sizes full_study = {{256, 512, 1024},
                                       {256, 512, 1024},
                                       {256 * 1024, 4 * 1024 * 1024, 32 * 1024 * 1024},
                                       384,
                                       2 * 1024 * 1024,
                                       11};
static const study_sizes quick_study = {
    {64, 128, 256}, {64, 128, 256}, {4096, 65536, 1024 * 1024}, 96, 65536, 3};

static bool run_study(const study_sizes *sizes, const options *o, measurements *all) {
    plan p = {.seed = o->seed,
              .runs = o->runs == 0 ? sizes->runs : o->runs,
              .kernel = o->kernel,
              .join = o->join,
              .progress = true};
    bool good = true;
    p.study = "kernels";
    for (size_t i = 0; good && i < 3; i++) {
        good = measure_kernels(&p, sizes->kernel_sizes[i], all);
    }
    p.study = "strong";
    for (size_t i = 0; good && i < 3; i++) {
        good = measure_multiply(&p, sizes->multiply_sizes[i], o->workers, o->worker_count, all);
    }
    for (size_t i = 0; good && i < 3; i++) {
        good = measure_scan(&p, sizes->scan_sizes[i], o->workers, o->worker_count, all);
    }
    /* More work for more workers. The sequential row of the first size is the one to compare with. */
    p.study = "weak";
    for (int scan = 0; scan <= 1; scan++) {
        bool first = true;
        for (size_t i = 0; good && i < o->worker_count; i++) {
            /* p times the work is a cube root of p on the side of a matrix. */
            size_t size = scan ? sizes->weak_scan * (size_t)o->workers[i]
                               : (size_t)lround((double)sizes->weak_multiply * cbrt(o->workers[i]));
            measurements some = {0};
            good = scan ? measure_scan(&p, size, &o->workers[i], 1, &some)
                        : measure_multiply(&p, size, &o->workers[i], 1, &some);
            for (size_t row = 0; row < some.count; row++) {
                if (first || some.rows[row].method != SEQUENTIAL) {
                    add_measurement(all, &some.rows[row]);
                }
            }
            first = false;
            free_measurements(&some);
        }
    }
    p.study = "join";
    for (size_t i = 0; good && i < o->worker_count; i++) {
        good = o->workers[i] == 1 || measure_join(&p, o->workers[i], all);
    }
    return good;
}

static int study(options *o) {
    static const int usual[] = {1, 2, 3, 4, 6, 8, 12, 16};
    static const int few[] = {1, 2, 4};
    char path[4096];
    if (o->worker_count == 0) {
        o->worker_count = o->quick ? fitting_workers(few, sizeof few / sizeof *few, o->workers)
                                   : fitting_workers(usual, sizeof usual / sizeof *usual, o->workers);
    }
    const study_sizes *sizes = o->quick ? &quick_study : &full_study;
    for (size_t i = 0; i < o->worker_count; i++) {
        if (sizes->weak_scan * (size_t)o->workers[i] > MAX_SCAN || i >= MAX_LIST) {
            fprintf(stderr, "speedup: a study takes at most %zu workers\n", MAX_SCAN / sizes->weak_scan);
            return MISTAKE;
        }
    }
    if (!make_folder(o->out)) {
        return MISTAKE;
    }
    measurements all = {0};
    describe_machine(all.machine, sizeof all.machine);
    snprintf(path, sizeof path, "%s/measurements.csv", o->out);
    bool good = run_study(sizes, o, &all) && write_csv(path, &all);
    free_measurements(&all);
    /* The tables and the charts come from the file, so that a report of it says the same. */
    good = good && read_csv(path, &all);
    if (good) {
        print_report(&all, use_colours(o));
        printf("\n%s\n\n%s\n", all_right, path);
        good = write_charts(&all, o->out);
    }
    free_measurements(&all);
    return good ? GOOD : WRONG_RESULT;
}

static int report(const options *o) {
    measurements all;
    if (o->file == NULL) {
        fprintf(stderr, "speedup: report needs the file of a study, as in: speedup report "
                        "build/study/measurements.csv\n");
        return MISTAKE;
    }
    if (!read_csv(o->file, &all) || !make_folder(o->out)) {
        return MISTAKE;
    }
    print_report(&all, use_colours(o));
    printf("\n");
    bool good = write_charts(&all, o->out);
    free_measurements(&all);
    return good ? GOOD : WRONG_RESULT;
}

static int explain(const options *o) {
    size_t count = o->size_count == 0 ? 15 : o->sizes[0];
    int workers = o->worker_count == 0 ? 4 : o->workers[0];
    if (count > EXPLAIN_NUMBERS || workers > EXPLAIN_WORKERS) {
        fprintf(stderr, "speedup: explain takes up to %d numbers and %d workers, to fit into the terminal\n",
                EXPLAIN_NUMBERS, EXPLAIN_WORKERS);
        return MISTAKE;
    }
    explain_scan(count, workers, o->seed);
    return GOOD;
}

int main(int argc, char **argv) {
    static const struct {
        const char *name, *flags;
    } commands[] = {
        {"multiply", "--size --workers --runs --kernel --seed"},
        {"scan", "--size --workers --runs --join --seed"},
        {"kernels", "--size --runs --seed"},
        {"join", "--workers --runs --seed"},
        {"study", "--workers --runs --kernel --join --seed --out --quick"},
        {"report", "--out"},
        {"explain", "--size --workers --seed"},
        {"limits", ""},
        {"rounding", "--size --seed"},
    };
    set_program_path(argv[0]);
    if (argc < 2 || strcmp(argv[1], "help") == 0 || strcmp(argv[1], "--help") == 0 ||
        strcmp(argv[1], "-h") == 0) {
        fputs(usage, argc < 2 ? stderr : stdout);
        return argc < 2 ? MISTAKE : GOOD;
    }
    size_t c = 0;
    while (c < sizeof commands / sizeof *commands && strcmp(argv[1], commands[c].name) != 0) {
        c++;
    }
    if (c == sizeof commands / sizeof *commands) {
        fprintf(stderr, "speedup: there is no command %s; speedup help lists them\n", argv[1]);
        return MISTAKE;
    }
    options o;
    if (!read_options(argc, argv, 2, commands[c].flags, strcmp(argv[1], "report") == 0, &o)) {
        return MISTAKE;
    }
    if (o.help) {
        fputs(usage, stdout);
        return GOOD;
    }
    if (strcmp(argv[1], "study") == 0) {
        return study(&o);
    }
    if (strcmp(argv[1], "report") == 0) {
        return report(&o);
    }
    if (strcmp(argv[1], "explain") == 0) {
        return explain(&o);
    }
    if (strcmp(argv[1], "limits") == 0) {
        print_limits();
        return GOOD;
    }
    if (strcmp(argv[1], "rounding") == 0) {
        show_rounding(o.size_count == 0 ? 1024 * 1024 : o.sizes[0], o.seed);
        return GOOD;
    }
    return measure_command(argv[1], &o);
}
