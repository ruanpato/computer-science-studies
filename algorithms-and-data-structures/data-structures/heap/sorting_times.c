// Times the heap sort and the sorts of ../sorting/product_sorting.c on the same products, by code.
//
// heap_sort() and qsort() sort an array of products, moving the records. The insertion and the selection sort
// are the ones of the program, as they are: they sort its doubly linked list by relinking nodes. The time is
// the one of the sort alone: making the array or the list is not counted, and neither is reading or printing,
// which the macros below take out of the program. Each time is the median of RUNS runs, each on a fresh copy
// of the same products.
//
//     sorting_times [SIZE...]
#include "../tests/random.h"
#include "heap.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// The program asks for the field to sort by, and 0 is the code.
#define main product_sorting_main
#define printf(...) ((void)0)
#define scanf(format, target) ((void)(*(target) = 0))
#include "../sorting/product_sorting.c"
#undef main
#undef printf
#undef scanf

#define SEED 77
#define RUNS 5
#define LARGEST 32000 // the two quadratic sorts take seconds from here on

typedef double (*timed_sort_t)(const product_t *products, int *codes,
                               int count); // seconds, or -1 without memory

static int compare_codes(const void *a, const void *b) {
    const product_t *first = a, *second = b;
    return (first->code > second->code) - (first->code < second->code);
}

static double seconds_since(clock_t start) {
    return (double)(clock() - start) / CLOCKS_PER_SEC;
}

typedef void (*array_sort_t)(void *items, size_t count, size_t item_size, heap_compare_t compare);

static double time_array(array_sort_t sort, const product_t *products, int *codes, int count) {
    product_t *copy = malloc((size_t)count * sizeof *copy);
    if (copy == NULL)
        return -1;
    memcpy(copy, products, (size_t)count * sizeof *copy);
    clock_t start = clock();
    sort(copy, (size_t)count, sizeof *copy, compare_codes);
    double seconds = seconds_since(start);
    for (int i = 0; i < count; i++)
        codes[i] = copy[i].code;
    free(copy);
    return seconds;
}

static double time_heap_sort(const product_t *products, int *codes, int count) {
    return time_array(heap_sort, products, codes, count);
}

static double time_qsort(const product_t *products, int *codes, int count) {
    return time_array(qsort, products, codes, count);
}

static double time_list(int (*sort)(list_t *), const product_t *products, int *codes, int count) {
    list_t *list = create_list();
    for (int i = 0; i < count; i++) {
        node_t *node = malloc(sizeof *node);
        if (node == NULL) {
            destroy_list(list);
            return -1;
        }
        *node = (node_t){products[i], list->last, NULL};
        if (list->last == NULL)
            list->first = node;
        else
            list->last->next = node;
        list->last = node;
        list->item_count++;
    }
    clock_t start = clock();
    sort(list);
    double seconds = seconds_since(start);
    node_t *node = list->first;
    for (int i = 0; i < count; i++, node = node->next)
        codes[i] = node->info.code;
    destroy_list(list);
    return seconds;
}

static double time_insertion_sort(const product_t *products, int *codes, int count) {
    return time_list(insertion_sort, products, codes, count);
}

static double time_selection_sort(const product_t *products, int *codes, int count) {
    return time_list(selection_sort, products, codes, count);
}

static const struct {
    const char *name;
    timed_sort_t run;
} sorts[] = {{"heap sort", time_heap_sort},
             {"qsort", time_qsort},
             {"insertion sort", time_insertion_sort},
             {"selection sort", time_selection_sort}};

#define SORTS (sizeof sorts / sizeof sorts[0])

static int compare_times(const void *a, const void *b) {
    double first = *(const double *)a, second = *(const double *)b;
    return (first > second) - (first < second);
}

// Prints the times of a size. Returns false, after saying why, when a sort did not give the codes in order or
// there is no memory.
static bool measure(int count) {
    random_t random = {SEED};
    bool right = true;
    product_t *products = calloc((size_t)count, sizeof *products);
    int *expected = malloc((size_t)count * sizeof *expected), *codes = malloc((size_t)count * sizeof *codes);
    if (products == NULL || expected == NULL || codes == NULL) {
        fprintf(stderr, "There is no memory for %d products.\n", count);
        right = false;
    }
    for (int i = 0; i < count && right; i++)
        products[i].code = random_below(&random, 1000000);
    if (right && time_qsort(products, expected, count) < 0)
        right = false;
    if (right)
        printf("%9d", count);
    for (size_t sort = 0; sort < SORTS && right; sort++) {
        double times[RUNS];
        for (int run = 0; run < RUNS && right; run++) {
            times[run] = sorts[sort].run(products, codes, count);
            if (times[run] < 0 || memcmp(codes, expected, (size_t)count * sizeof *codes) != 0) {
                fprintf(stderr, "\n%s did not sort %d products.\n", sorts[sort].name, count);
                right = false;
            }
        }
        if (right) {
            qsort(times, RUNS, sizeof times[0], compare_times);
            printf(" %15.3f", times[RUNS / 2] * 1000);
            fflush(stdout);
        }
    }
    if (right)
        printf("\n");
    free(products);
    free(expected);
    free(codes);
    return right;
}

// Reads a number of products. Returns 0 for anything that is not a whole number from 1 to LARGEST.
static int parse_size(const char *text) {
    char *end;
    long size = strtol(text, &end, 10);
    return *end == '\0' && size >= 1 && size <= LARGEST ? (int)size : 0;
}

int main(int argc, char **argv) {
    static const int default_sizes[] = {1000, 2000, 4000, 8000, 16000};
    int sizes = argc > 1 ? argc - 1 : (int)(sizeof default_sizes / sizeof default_sizes[0]);
    for (int i = 1; i < argc; i++) {
        if (parse_size(argv[i]) == 0) {
            fprintf(stderr,
                    "%s is not a size. Give one or more numbers of products, from 1 to %d, or none.\n",
                    argv[i], LARGEST);
            return 2;
        }
    }
    printf("Milliseconds to sort products of %zu bytes by code, median of %d runs\n\n%9s", sizeof(product_t),
           RUNS, "products");
    for (size_t sort = 0; sort < SORTS; sort++)
        printf(" %15s", sorts[sort].name);
    printf("\n");
    for (int i = 0; i < sizes; i++)
        if (!measure(argc > 1 ? parse_size(argv[i + 1]) : default_sizes[i]))
            return 1;
    return 0;
}
