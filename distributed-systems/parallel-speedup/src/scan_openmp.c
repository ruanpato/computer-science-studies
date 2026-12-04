#include "scan.h"

#include <omp.h>
#include <stdlib.h>

#include "memory.h"
#include "split.h"

scan_work scan_openmp(int threads, size_t count, const uint64_t *x, uint64_t *y) {
    scan_work work = {0, 0};
    uint64_t *before = NULL; /* before[b]: the sum of everything to the left of block b */
    uint64_t first_step = 0; /* additions of the busiest thread in each step */
    uint64_t second_step = 0;
    uint64_t total = 0;
#pragma omp parallel num_threads(threads) default(none) shared(count, x, y, before)                          \
    reduction(max : first_step, second_step) reduction(+ : total)
    {
        size_t team = (size_t)omp_get_num_threads(); /* perhaps fewer than were asked for */
        size_t me = (size_t)omp_get_thread_num();
        /* The thread that comes first makes the table; the barrier at the end of single holds the others. */
#pragma omp single
        before = allocate(team + 1, sizeof *before);

        /* Step 1: thread t takes block t. Nothing is to the left of block 0, so its scan is final. */
        slice s = split(count, team + 1, me);
        uint64_t sum = me == 0 ? scan_block(s.count, x, 0, y)
                               : sum_block(s.count, x + s.first); /* blocks 1 to team - 1 */
        before[me + 1] = sum;
        first_step = s.count;
        total = s.count;
#pragma omp barrier

        /* Between the steps: one thread turns the sums of the blocks into offsets. */
#pragma omp single
        {
            before[0] = 0;
            for (size_t block = 1; block <= team; block++) {
                before[block] += before[block - 1];
            }
        }

        /* Step 2: thread t takes block t + 1, whose offset is known now. */
        s = split(count, team + 1, me + 1);
        scan_block(s.count, x + s.first, before[me + 1], y + s.first);
        second_step = s.count;
        total += s.count;
    }
    free(before);
    work.total = total;
    work.longest = first_step + second_step;
    return work;
}
