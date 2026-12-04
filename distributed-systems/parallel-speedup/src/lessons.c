#include "lessons.h"

#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "input.h"
#include "memory.h"
#include "options.h"
#include "scan.h"
#include "split.h"
#include "stats.h"

/* A table whose cells are texts, one column for each block. */
enum { CELL = 160 };

static void put_numbers(char *cell, size_t count, const uint64_t *numbers) {
    size_t used = 0;
    cell[0] = '\0';
    for (size_t i = 0; i < count && used < CELL; i++) {
        used += (size_t)snprintf(cell + used, CELL - used, "%s%" PRIu64, i == 0 ? "" : " ", numbers[i]);
    }
}

static void print_line(const char *name, size_t columns, char (*cells)[CELL], const int *widths) {
    printf("  %-10s", name);
    size_t last = columns;
    while (last > 0 && cells[last - 1][0] == '\0') {
        last--; /* no spaces at the end of a line */
    }
    for (size_t i = 0; i < last; i++) {
        printf(i + 1 < last ? "  %-*s" : "  %.*s", i + 1 < last ? widths[i] : CELL, cells[i]);
    }
    printf("\n");
}

/* Wide enough for the numbers, the sums and the headings of each block. */
static void find_widths(size_t blocks, size_t count, const uint64_t *x, const uint64_t *y, int *widths) {
    char cell[CELL];
    for (size_t b = 0; b < blocks; b++) {
        slice s = split(count, blocks, b);
        widths[b] = 10;
        put_numbers(cell, s.count, x + s.first);
        widths[b] = (int)strlen(cell) > widths[b] ? (int)strlen(cell) : widths[b];
        put_numbers(cell, s.count, y + s.first);
        widths[b] = (int)strlen(cell) > widths[b] ? (int)strlen(cell) : widths[b];
    }
}

static void explain_threads(size_t count, const uint64_t *x, uint64_t *y, size_t threads) {
    size_t blocks = threads + 1;
    char cells[EXPLAIN_WORKERS + 1][CELL];
    int widths[EXPLAIN_WORKERS + 1];
    uint64_t before[EXPLAIN_WORKERS + 2] = {0};
    scan_sequential(count, x, y);
    find_widths(blocks, count, x, y, widths);

    printf("With %zu threads: %zu blocks, one more than threads\n\n", threads, blocks);
    for (size_t b = 0; b < blocks; b++) {
        snprintf(cells[b], CELL, "block %zu", b);
    }
    print_line("", blocks, cells, widths);
    for (size_t b = 0; b < blocks; b++) {
        slice s = split(count, blocks, b);
        put_numbers(cells[b], s.count, x + s.first);
    }
    print_line("numbers", blocks, cells, widths);

    memset(y, 0, count * sizeof *y);
    for (size_t b = 0; b < threads; b++) {
        slice s = split(count, blocks, b);
        uint64_t sum = b == 0 ? scan_block(s.count, x, 0, y) : sum_block(s.count, x + s.first);
        if (b == 0) {
            put_numbers(cells[b], s.count, y);
        } else {
            snprintf(cells[b], CELL, "sum %" PRIu64, sum);
        }
        before[b + 1] = before[b] + sum;
    }
    cells[threads][0] = '\0';
    print_line("step 1", blocks, cells, widths);
    for (size_t b = 0; b < threads; b++) {
        snprintf(cells[b], CELL, "(thread %zu)", b);
    }
    print_line("", blocks, cells, widths);
    for (size_t b = 1; b < blocks; b++) {
        snprintf(cells[b], CELL, "left: %" PRIu64, before[b]);
    }
    cells[0][0] = '\0';
    print_line("between", blocks, cells, widths);
    for (size_t b = 1; b < blocks; b++) {
        slice s = split(count, blocks, b);
        scan_block(s.count, x + s.first, before[b], y + s.first);
        put_numbers(cells[b], s.count, y + s.first);
    }
    print_line("step 2", blocks, cells, widths);
    for (size_t b = 1; b < blocks; b++) {
        snprintf(cells[b], CELL, "(thread %zu)", b - 1);
    }
    print_line("", blocks, cells, widths);

    /* The counts come from the program itself. */
    scan_work work = scan_openmp((int)threads, count, x, y);
    printf("\n  Additions: %zu in the plain loop. Here %" PRIu64 ", of which %" PRIu64
           " after one another:\n  at most %.2f times as fast, when every addition takes the same time.\n",
           count, work.total, work.longest, work.longest == 0 ? 1.0 : (double)count / (double)work.longest);
}

static void explain_processes(size_t count, const uint64_t *x, uint64_t *y, size_t processes) {
    char cells[EXPLAIN_WORKERS][CELL];
    int widths[EXPLAIN_WORKERS];
    uint64_t sums[EXPLAIN_WORKERS];
    uint64_t own[EXPLAIN_WORKERS];
    scan_sequential(count, x, y);
    find_widths(processes, count, x, y, widths);

    printf("\nWith %zu processes: a block for each one, which it keeps in both steps\n\n", processes);
    for (size_t p = 0; p < processes; p++) {
        snprintf(cells[p], CELL, "process %zu", p);
    }
    print_line("", processes, cells, widths);
    for (size_t p = 0; p < processes; p++) {
        slice s = split(count, processes, p);
        put_numbers(cells[p], s.count, x + s.first);
    }
    print_line("numbers", processes, cells, widths);
    for (size_t p = 0; p < processes; p++) {
        slice s = split(count, processes, p);
        /* The last process has nobody to its right, so it does not sum. */
        bool sums_up = p == 0 || p + 1 < processes;
        own[p] = sums[p] = sums_up ? sum_block(s.count, x + s.first) : 0;
        if (sums_up) {
            snprintf(cells[p], CELL, "sum %" PRIu64, own[p]);
        } else {
            snprintf(cells[p], CELL, "waits");
        }
    }
    print_line("step 1", processes, cells, widths);
    for (size_t distance = 1; distance < processes; distance *= 2) {
        char name[32];
        uint64_t received[EXPLAIN_WORKERS] = {0};
        for (size_t p = distance; p < processes; p++) {
            received[p] = sums[p - distance];
        }
        for (size_t p = 0; p < processes; p++) {
            if (p < distance) {
                cells[p][0] = '\0';
            } else {
                snprintf(cells[p], CELL, "+%" PRIu64 " = %" PRIu64, received[p], sums[p] + received[p]);
            }
            sums[p] += received[p];
        }
        snprintf(name, sizeof name, "from %zu", distance);
        print_line(name, processes, cells, widths);
    }
    for (size_t p = 0; p < processes; p++) {
        snprintf(cells[p], CELL, "left: %" PRIu64, sums[p] - own[p]);
    }
    print_line("between", processes, cells, widths);
    for (size_t p = 0; p < processes; p++) {
        slice s = split(count, processes, p);
        scan_block(s.count, x + s.first, sums[p] - own[p], y + s.first);
        put_numbers(cells[p], s.count, y + s.first);
    }
    print_line("step 2", processes, cells, widths);
    printf("\n  \"from 2\" is a round of messages in which each process hears from the one two places to its "
           "left.\n"
           "  %" PRIu64 " messages in all; a chain would send %" PRIu64 ", one after the other.\n"
           "  Process 0 writes its block in step 1 already, because nothing is to its left.\n",
           join_messages(JOIN_DOUBLING, (int)processes), join_messages(JOIN_CHAIN, (int)processes));
}

void explain_scan(size_t count, int workers, uint64_t seed) {
    uint64_t *x = allocate(count, sizeof *x);
    uint64_t *y = allocate(count, sizeof *y);
    for (size_t i = 0; i < count; i++) {
        x[i] = random_word(seed, i) % 9 + 1;
    }
    printf("The prefix sum of %zu numbers: each one becomes the sum of itself and all before it.\n\n", count);
    explain_threads(count, x, y, (size_t)workers);
    explain_processes(count, x, y, (size_t)workers);
    free(y);
    free(x);
}

void print_limits(void) {
    static const int workers[] = {1, 2, 4, 8, 16, 32, 64, 1024};
    static const double serial[] = {0.01, 0.05, 0.10, 0.25};
    printf("The most that a program can gain, before anything is measured\n\n"
           "              Amdahl's law, with a serial part of      prefix sum       looks like a serial part "
           "of\n"
           "  workers       1 %%      5 %%     10 %%     25 %%      threads  processes      threads  "
           "processes\n");
    for (size_t i = 0; i < sizeof workers / sizeof *workers; i++) {
        int p = workers[i];
        printf("  %7d", p);
        for (size_t s = 0; s < sizeof serial / sizeof *serial; s++) {
            printf(" %9.2f", amdahl(serial[s], p));
        }
        double threads = scan_limit_extra_block(p);
        double processes = scan_limit_blocks(p);
        printf("    %9.1f %10.1f", threads, processes);
        if (p > 1) {
            printf("    %7.1f %% %8.1f %%", 100.0 * serial_fraction(threads, p),
                   100.0 * serial_fraction(processes, p));
        }
        printf("\n");
    }
    printf("\nThe prefix sum has no serial part here: it does nearly every addition twice. "
           "With p threads and p + 1 blocks\n"
           "that leaves (p + 1) / 2, and with a block for each of p processes p / 2. "
           "Every addition counts the same there,\n"
           "although the sum of a block is faster than its prefix sums, "
           "which wait for each other and are stored.\n");
}

void show_rounding(size_t count, uint64_t seed) {
    static const size_t blocks[] = {1, 2, 3, 4, 8, 16};
    char size[SIZE_TEXT];
    double *x = allocate(count, sizeof *x);
    double *plain = allocate(count, sizeof *plain);
    double *y = allocate(count, sizeof *y);
    fill_doubles(seed, count, x);
    scan_doubles(1, count, x, plain);
    printf("The prefix sum of %s doubles from -1 to 1, with the algorithm of the threads\n\n"
           "  blocks  results with other bits  largest difference  last result\n",
           size_text(count, size));
    for (size_t b = 0; b < sizeof blocks / sizeof *blocks; b++) {
        scan_doubles(blocks[b], count, x, y);
        size_t different = 0;
        double largest = 0.0;
        for (size_t i = 0; i < count; i++) {
            different += y[i] != plain[i];
            largest = fmax(largest, fabs(y[i] - plain[i]));
        }
        printf("  %6zu  %23zu  %18.2e  %11.15g\n", blocks[b], different, largest,
               count == 0 ? 0.0 : y[count - 1]);
    }
    printf("\nThe sum of doubles rounds after each addition, so that other groups give other bits. The "
           "programs of this\n"
           "work sum integers of 64 bits, for which every grouping is the same.\n");
    free(y);
    free(plain);
    free(x);
}
