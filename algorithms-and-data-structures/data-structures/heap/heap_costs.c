// Counts the comparisons that each operation of the heap makes, for n keys in random order and in descending
// order, the worst one for the insertions. The keys come from a fixed seed, so the table is always the same.
#include "../tests/random.h"
#include "heap.h"
#include <math.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

#define SEED 77

static const int sizes[] = {10, 100, 1000, 10000, 100000};

static unsigned long comparisons;

static int compare_ints(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

typedef struct {
    unsigned long total, largest;
} cost_t;

static void count_operation(cost_t *cost) {
    cost->total += comparisons;
    if (comparisons > cost->largest)
        cost->largest = comparisons;
    comparisons = 0;
}

static bool print_row(int *keys, int n) {
    cost_t insert = {0, 0}, extract = {0, 0}, build = {0, 0}, sort = {0, 0};
    heap_t heap;
    bool ready = true;
    heap_init(&heap, sizeof(int), compare_ints);
    comparisons = 0;
    for (int i = 0; i < n && ready; i++) {
        ready = heap_insert(&heap, &keys[i]);
        count_operation(&insert);
    }
    while (heap_extract_min(&heap, NULL))
        count_operation(&extract);
    ready = ready && heap_build(&heap, keys, (size_t)n);
    count_operation(&build);
    heap_free(&heap);
    if (!ready) {
        fprintf(stderr, "There is no memory for a heap of %d keys.\n", n);
        return false;
    }
    heap_sort(keys, (size_t)n, sizeof(int), compare_ints);
    count_operation(&sort);
    printf("%8d %7.1f %9.2f %8lu %9.2f %8lu %9.2f %9.2f\n", n, log2(n), (double)insert.total / n,
           insert.largest, (double)extract.total / n, extract.largest, (double)build.total / n,
           (double)sort.total / n);
    return true;
}

static bool print_table(const char *title, bool descending) {
    random_t random = {SEED};
    printf("Comparisons per key, for n keys in %s order\n\n", title);
    printf("                     insert             extract-min         build  heap sort\n");
    printf("       n  log2 n   average  largest   average  largest   average   average\n");
    for (size_t i = 0; i < sizeof sizes / sizeof sizes[0]; i++) {
        int n = sizes[i];
        int *keys = malloc((size_t)n * sizeof *keys);
        if (keys == NULL) {
            fprintf(stderr, "There is no memory for %d keys.\n", n);
            return false;
        }
        for (int j = 0; j < n; j++)
            keys[j] = descending ? n - j : (int)(random_next(&random) >> 1);
        bool printed = print_row(keys, n);
        free(keys);
        if (!printed)
            return false;
    }
    printf("\n");
    return true;
}

int main(void) {
    return print_table("random", false) && print_table("descending", true) ? 0 : 1;
}
