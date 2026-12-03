// Measures the sorts of the area on inputs of growing size and writes a CSV line for each algorithm, input
// and size: the comparisons, the stack it used, and the median, the smallest and the largest of the times of
// its runs.
//
// Every sort runs through the signature of qsort(), on items of 8 bytes: a key and the place where the item
// was. The timed runs use a plain comparison function. One more run, which is not timed, uses a function that
// counts its calls and keeps the lowest address of the stack that it sees. Each run starts from a fresh copy
// of the same input and has to give a sorted permutation of it.
//
// The numbers go to the standard output, and the progress and the limits to the standard error.
#define _POSIX_C_SOURCE 200809L
#include "../heap/heap.h"
#include "../tests/random.h"
#include "sorts.h"
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define SMALLEST 256
#define LARGEST 1048576  // 2^20
#define QUADRATIC 16384  // 2^14: from here on, n^2 comparisons take too long
#define MOST_RUNS 99     // an odd number, like every number of runs, so that the median is one of them
#define DISTINCT_KEYS 16 // of the input with many duplicates

typedef struct {
    int key; // the first field, as the two sorts of the list need
    int place;
} item_t;

enum { RANDOM, SORTED, REVERSED, DUPLICATES, INPUTS };

static const char *const input_names[INPUTS] = {"random", "sorted", "reversed", "duplicates"};

// The largest size of each input, in the order of the names above. The comparisons of a sort that stops early
// grow with n^2 on that input, or its moves do. On the last three, the quick sort also makes as many calls
// inside each other as there are items, or a good part of them, and would run out of stack.
static const struct {
    const char *name;
    sort_t run;
    int largest[INPUTS];
} algorithms[] = {
    {"insertion", insertion_sort, {QUADRATIC, LARGEST, QUADRATIC, QUADRATIC}},
    {"binary-insertion", binary_insertion_sort, {QUADRATIC, LARGEST, QUADRATIC, QUADRATIC}},
    {"selection", selection_sort, {QUADRATIC, QUADRATIC, QUADRATIC, QUADRATIC}},
    {"list-insertion", list_insertion_sort, {QUADRATIC, QUADRATIC, QUADRATIC, QUADRATIC}},
    {"list-selection", list_selection_sort, {QUADRATIC, QUADRATIC, QUADRATIC, QUADRATIC}},
    {"merge", merge_sort, {LARGEST, LARGEST, LARGEST, LARGEST}},
    {"quick", quick_sort, {LARGEST, QUADRATIC, QUADRATIC, QUADRATIC}},
    {"heap", heap_sort, {LARGEST, LARGEST, LARGEST, LARGEST}},
    {"qsort", qsort, {LARGEST, LARGEST, LARGEST, LARGEST}},
};

#define ALGORITHMS (int)(sizeof algorithms / sizeof algorithms[0])

typedef struct {
    int largest, runs;
    uint32_t seed;
    int algorithm, input; // the only one to run, or -1
    bool only_list;       // say what there is and stop
} options_t;

typedef struct {
    item_t *input, *items;
    bool *seen;
} arrays_t;

static unsigned long long comparisons;
static uintptr_t lowest_address;

static int compare_keys(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    return (first > second) - (first < second);
}

static int compare_and_count(const void *a, const void *b) {
    char here;
    uintptr_t address = (uintptr_t)&here; // the stack grows towards the lower addresses
    if (address < lowest_address)
        lowest_address = address;
    comparisons++;
    return compare_keys(a, b);
}

static void fill(item_t *items, int count, int input, uint32_t seed) {
    random_t random = {seed};
    for (int i = 0; i < count; i++) {
        items[i].place = i;
        items[i].key = input == REVERSED     ? count - 1 - i
                       : input == DUPLICATES ? random_below(&random, DISTINCT_KEYS)
                                             : i;
    }
    for (int i = count - 1; i > 0 && input == RANDOM; i--) {
        int other = random_below(&random, i + 1), key = items[i].key;
        items[i].key = items[other].key;
        items[other].key = key;
    }
}

static bool is_sorted_permutation(const arrays_t *arrays, int count) {
    const item_t *items = arrays->items;
    memset(arrays->seen, 0, (size_t)count * sizeof arrays->seen[0]);
    for (int i = 0; i < count; i++) {
        int place = items[i].place;
        if (place < 0 || place >= count || arrays->seen[place] || items[i].key != arrays->input[place].key ||
            (i > 0 && items[i - 1].key > items[i].key))
            return false;
        arrays->seen[place] = true;
    }
    return true;
}

static int compare_times(const void *a, const void *b) {
    long long first = *(const long long *)a, second = *(const long long *)b;
    return (first > second) - (first < second);
}

// The processor time of the program, in nanoseconds: what other programs take is not in it.
static long long now(void) {
    struct timespec time;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &time);
    return (long long)time.tv_sec * 1000000000 + time.tv_nsec;
}

// Runs an algorithm on the input that is ready and writes its line. Returns false when a run does not sort.
static bool measure(int algorithm, int input, int count, int runs, const arrays_t *arrays) {
    long long times[MOST_RUNS];
    size_t size = (size_t)count * sizeof arrays->items[0];
    for (int run = 0; run < runs; run++) {
        memcpy(arrays->items, arrays->input, size);
        long long start = now();
        algorithms[algorithm].run(arrays->items, (size_t)count, sizeof arrays->items[0], compare_keys);
        times[run] = now() - start;
        if (!is_sorted_permutation(arrays, count))
            return false;
    }
    qsort(times, (size_t)runs, sizeof times[0], compare_times);

    char here;
    uintptr_t top = (uintptr_t)&here;
    lowest_address = top;
    comparisons = 0;
    memcpy(arrays->items, arrays->input, size);
    algorithms[algorithm].run(arrays->items, (size_t)count, sizeof arrays->items[0], compare_and_count);
    if (!is_sorted_permutation(arrays, count))
        return false;
    printf("%s,%s,%d,%llu,%lu,%d,%.3f,%.3f,%.3f\n", algorithms[algorithm].name, input_names[input], count,
           comparisons, (unsigned long)(top - lowest_address), runs, times[runs / 2] / 1000.0,
           times[0] / 1000.0, times[runs - 1] / 1000.0);
    fflush(stdout);
    return true;
}

static bool is_chosen(const options_t *options, int algorithm, int input, int count) {
    return (options->algorithm < 0 || options->algorithm == algorithm) &&
           (options->input < 0 || options->input == input) && count <= algorithms[algorithm].largest[input];
}

static void show_progress(int done, int all, int algorithm, int input, int count) {
    char bar[] = "....................";
    memset(bar, '#', (size_t)(done * 20 / all));
    fprintf(stderr, "\r\033[K[%s] %3d of %d  %s, %s, %d items", bar, done, all, algorithms[algorithm].name,
            input_names[input], count);
}

static bool measure_all(const options_t *options, const arrays_t *arrays) {
    bool progress = isatty(STDERR_FILENO), right = true;
    int all = 0, done = 0;
    for (int count = SMALLEST; count <= options->largest; count *= 2)
        for (int input = 0; input < INPUTS; input++)
            for (int algorithm = 0; algorithm < ALGORITHMS; algorithm++)
                all += is_chosen(options, algorithm, input, count);
    printf("algorithm,input,size,comparisons,stack_bytes,runs,median_us,fastest_us,slowest_us\n");
    for (int count = SMALLEST; count <= options->largest; count *= 2) {
        for (int input = 0; input < INPUTS; input++) {
            fill(arrays->input, count, input, options->seed);
            for (int algorithm = 0; algorithm < ALGORITHMS && right; algorithm++) {
                if (!is_chosen(options, algorithm, input, count))
                    continue;
                if (progress)
                    show_progress(done++, all, algorithm, input, count);
                right = measure(algorithm, input, count, options->runs, arrays);
                if (!right)
                    fprintf(stderr, "\n%s did not sort the %s input of %d items.\n",
                            algorithms[algorithm].name, input_names[input], count);
            }
        }
    }
    if (progress)
        fprintf(stderr, "\r\033[K");
    return right;
}

// Says which algorithms stop before the largest size, and on which inputs.
static void print_limits(FILE *file, const options_t *options) {
    for (int algorithm = 0; algorithm < ALGORITHMS; algorithm++) {
        const char *separator = " items on these inputs: ";
        for (int input = 0; input < INPUTS; input++) {
            int largest = algorithms[algorithm].largest[input];
            if (largest >= options->largest || !is_chosen(options, algorithm, input, SMALLEST))
                continue;
            if (separator[0] == ' ')
                fprintf(file, "%s stops at %d", algorithms[algorithm].name, largest);
            fprintf(file, "%s%s", separator, input_names[input]);
            separator = ", ";
        }
        if (separator[0] == ',')
            fprintf(file, "\n");
    }
}

static int print_usage(FILE *file, int status) {
    fprintf(file,
            "usage: sorting_bench [OPTION]...\n\n"
            "Measures the sorts and writes a CSV line for each algorithm, input and size.\n\n"
            "  --largest N         the sizes are %d, twice that and so on, up to N (%d)\n"
            "  --runs N            an odd number of timed runs, up to %d (5)\n"
            "  --seed N            the seed of the random inputs (124)\n"
            "  --algorithm NAME    only this algorithm\n"
            "  --input NAME        only this input\n"
            "  --list              the algorithms, the inputs and the limits of size, without measuring\n"
            "  --help              this text\n",
            SMALLEST, LARGEST, MOST_RUNS);
    return status;
}

static void print_list(const options_t *options) {
    printf("algorithms:");
    for (int algorithm = 0; algorithm < ALGORITHMS; algorithm++)
        printf(" %s", algorithms[algorithm].name);
    printf("\ninputs:");
    for (int input = 0; input < INPUTS; input++)
        printf(" %s", input_names[input]);
    printf("\n\n");
    print_limits(stdout, options);
}

// Reads a whole number from smallest to largest. Returns false for anything else.
static bool parse_number(const char *text, long smallest, long largest, long *number) {
    char *end;
    *number = strtol(text, &end, 10);
    return end != text && *end == '\0' && *number >= smallest && *number <= largest;
}

// Reads the options. Returns false, after saying why, when one is wrong.
static bool parse_options(int argc, char **argv, options_t *options) {
    for (int i = 1; i < argc; i++) {
        const char *name = argv[i], *value = i + 1 < argc ? argv[i + 1] : "";
        long number = 0;
        if (strcmp(name, "--list") == 0) {
            options->only_list = true;
            continue;
        }
        if (strcmp(name, "--largest") == 0 && parse_number(value, SMALLEST, LARGEST, &number)) {
            options->largest = (int)number;
        } else if (strcmp(name, "--runs") == 0 && parse_number(value, 1, MOST_RUNS, &number) &&
                   number % 2 == 1) {
            options->runs = (int)number;
        } else if (strcmp(name, "--seed") == 0 && parse_number(value, 1, INT32_MAX, &number)) {
            options->seed = (uint32_t)number;
        } else if (strcmp(name, "--algorithm") == 0 || strcmp(name, "--input") == 0) {
            bool is_algorithm = name[2] == 'a';
            int found = -1;
            for (int j = 0; j < (is_algorithm ? ALGORITHMS : INPUTS); j++)
                if (strcmp(value, is_algorithm ? algorithms[j].name : input_names[j]) == 0)
                    found = j;
            if (found < 0) {
                fprintf(stderr, "There is no %s called \"%s\". Try --list.\n", name + 2, value);
                return false;
            }
            *(is_algorithm ? &options->algorithm : &options->input) = found;
        } else {
            fprintf(stderr, "\"%s %s\" is not right. Try --help.\n", name, value);
            return false;
        }
        i++;
    }
    return true;
}

int main(int argc, char **argv) {
    options_t options = {LARGEST, 5, 124, -1, -1, false};
    if (argc == 2 && strcmp(argv[1], "--help") == 0)
        return print_usage(stdout, 0);
    if (!parse_options(argc, argv, &options))
        return 2;
    if (options.only_list) {
        print_list(&options);
        return 0;
    }
    print_limits(stderr, &options);
    size_t largest = (size_t)options.largest;
    arrays_t arrays = {malloc(largest * sizeof(item_t)), malloc(largest * sizeof(item_t)),
                       malloc(largest * sizeof(bool))};
    bool right = arrays.input != NULL && arrays.items != NULL && arrays.seen != NULL;
    if (!right)
        fprintf(stderr, "There is no memory for %d items. Try a smaller --largest.\n", options.largest);
    right = right && measure_all(&options, &arrays);
    free(arrays.input);
    free(arrays.items);
    free(arrays.seen);
    return right ? 0 : 1;
}
