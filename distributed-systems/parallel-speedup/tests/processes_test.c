/* Tests of the programs with MPI. Started once with many processes, it makes a group of 1 process, one of 2,
   and so on up to all of them, and runs every size in each group: mpirun -n 17 processes_test mpirun -n 5
   processes_test --small */
#include <inttypes.h>
#include <math.h>
#include <mpi.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "check.h"
#include "input.h"
#include "matrix_mpi.h"
#include "memory.h"
#include "scan_mpi.h"
#include "split.h"
#include "stats.h"

static void test_multiply(MPI_Comm group, int me, int processes, size_t n) {
    double *a = NULL, *b = NULL, *c = NULL, *expected = NULL;
    if (me == 0) {
        a = allocate(n * n, sizeof *a);
        b = allocate(n * n, sizeof *b);
        c = allocate(n * n, sizeof *c);
        expected = allocate(n * n, sizeof *expected);
        fill_doubles(n, n * n, a);
        fill_doubles(n + 1000, n * n, b);
        multiply_sequential(KERNEL_TEXTBOOK, n, a, b, expected);
    }
    for (kernel k = 0; k < KERNEL_COUNT; k++) {
        if (me == 0) {
            memset(c, 0xff, n * n * sizeof *c);
        }
        mpi_work work = multiply_mpi(group, k, n, a, b, c);
        uint64_t rows = (n + (size_t)processes - 1) / (size_t)processes;
        CHECK(work.total == (uint64_t)n * n * n, "size %zu, %d processes: %" PRIu64, n, processes,
              work.total);
        CHECK(work.busiest == rows * n * n, "size %zu, %d processes: %" PRIu64, n, processes, work.busiest);
        if (me == 0) {
            CHECK(same_doubles(n * n, c, expected), "%s, size %zu, %d processes", kernel_name(k), n,
                  processes);
        }
    }
    free(expected);
    free(c);
    free(b);
    free(a);
}

static void test_scan(MPI_Comm group, int me, int processes, size_t n) {
    uint64_t *x = NULL, *y = NULL, *expected = NULL;
    if (me == 0) {
        x = allocate(n, sizeof *x);
        y = allocate(n, sizeof *y);
        expected = allocate(n, sizeof *expected);
        fill_words(n, n, x);
        scan_sequential(n, x, expected);
    }
    for (join how = 0; how < JOIN_COUNT; how++) {
        if (me == 0) {
            memset(y, 0xff, n * sizeof *y);
        }
        mpi_work work = scan_mpi(group, how, n, x, y);
        if (me == 0) {
            CHECK(same_words(n, y, expected), "%s, size %zu, %d processes", join_name(how), n, processes);
        }
        /* Every block twice, except for the first and the last one. One process has a single block. */
        uint64_t first = split(n, (size_t)processes, 0).count;
        uint64_t last = split(n, (size_t)processes, (size_t)processes - 1).count;
        uint64_t total = processes == 1 ? n : 2 * (uint64_t)n - first - last;
        CHECK(work.total == total, "size %zu, %d processes: %" PRIu64, n, processes, work.total);
        uint64_t second = processes == 1 ? 0 : split(n, (size_t)processes, 1).count;
        CHECK(work.busiest == first + second, "size %zu, %d processes: %" PRIu64, n, processes, work.busiest);
        if (n > 0 && n % (size_t)processes == 0) {
            CHECK(fabs((double)n / (double)work.busiest - scan_limit_blocks(processes)) < 1e-12,
                  "size %zu, %d processes: %" PRIu64, n, processes, work.busiest);
        }
    }
    free(expected);
    free(y);
    free(x);
}

/* One number for each process: the chain and the doubling against MPI_Scan, and their messages. */
static void test_join(MPI_Comm group, int me, int processes) {
    for (uint64_t seed = 1; seed <= 20; seed++) {
        uint64_t mine = random_word(seed, (uint64_t)me);
        uint64_t expected = 0;
        MPI_Scan(&mine, &expected, 1, MPI_UINT64_T, MPI_SUM, group);
        for (join how = 0; how < JOIN_COUNT; how++) {
            uint64_t sent = 0, all = 0;
            uint64_t sum = join_scan(group, how, mine, &sent);
            CHECK(sum == expected, "%s, process %d of %d", join_name(how), me, processes);
            MPI_Allreduce(&sent, &all, 1, MPI_UINT64_T, MPI_SUM, group);
            CHECK(all == join_messages(how, processes), "%s, %d processes: %" PRIu64, join_name(how),
                  processes, all);
        }
    }
}

/* An array with one number for each process is the problem that MPI_Scan solves. */
static void test_scan_against_the_library(MPI_Comm group, int me, int processes) {
    uint64_t *x = NULL, *y = NULL, *library = NULL;
    if (me == 0) {
        x = allocate((size_t)processes, sizeof *x);
        y = allocate((size_t)processes, sizeof *y);
        library = allocate((size_t)processes, sizeof *library);
        fill_words(99, (size_t)processes, x);
    }
    uint64_t mine = random_word(99, (uint64_t)me);
    uint64_t sum = 0;
    MPI_Scan(&mine, &sum, 1, MPI_UINT64_T, MPI_SUM, group);
    MPI_Gather(&sum, 1, MPI_UINT64_T, library, 1, MPI_UINT64_T, 0, group);
    scan_mpi(group, JOIN_DOUBLING, (size_t)processes, x, y);
    if (me == 0) {
        CHECK(same_words((size_t)processes, y, library), "%d processes", processes);
    }
    free(library);
    free(y);
    free(x);
}

int main(int argc, char **argv) {
    static const size_t sides[] = {0, 1, 2, 3, 7, 16, 17, 33, 65};
    static const size_t lengths[] = {0, 1, 2, 5, 16, 17, 18, 97, 720, 5040, 100003};
    static const size_t small_sides[] = {0, 1, 3, 9};
    static const size_t small_lengths[] = {0, 1, 3, 60};
    MPI_Init(&argc, &argv);
    int world_rank, world_size;
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    bool small = argc > 1 && strcmp(argv[1], "--small") == 0;
    for (int processes = 1; processes <= world_size; processes++) {
        MPI_Comm group;
        MPI_Comm_split(MPI_COMM_WORLD, world_rank < processes ? 0 : MPI_UNDEFINED, world_rank, &group);
        if (group == MPI_COMM_NULL) {
            continue;
        }
        int me = world_rank;
        for (size_t i = 0; i < (small ? sizeof small_sides : sizeof sides) / sizeof *sides; i++) {
            test_multiply(group, me, processes, small ? small_sides[i] : sides[i]);
        }
        for (size_t i = 0; i < (small ? sizeof small_lengths : sizeof lengths) / sizeof *lengths; i++) {
            test_scan(group, me, processes, small ? small_lengths[i] : lengths[i]);
        }
        test_join(group, me, processes);
        test_scan_against_the_library(group, me, processes);
        MPI_Comm_free(&group);
    }
    int mine[2] = {checks_done, checks_failed};
    int all[2];
    MPI_Allreduce(mine, all, 2, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
    if (world_rank == 0) {
        printf("%d of %d checks passed\n", all[0] - all[1], all[0]);
    }
    MPI_Finalize();
    return world_rank == 0 && all[1] > 0 ? 1 : 0; /* only process 0, as in speedup_mpi.c */
}
