// Unit tests of the sorts of the bench, of heap_sort() and of qsort(), which the bench also runs.
#include "../../heap/heap.h"
#include "../../tests/check.h"
#include "../../tests/check_malloc.h"
#include "../../tests/random.h"
#include "../sorts.h"
#include <math.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// The key is the first field, as the two sorts of the list need. The place is where the item was before the
// sort.
typedef struct {
    int key, place;
} item_t;

static const struct {
    const char *name;
    sort_t run;
    bool stable;
} sorts[] = {{"insertion", insertion_sort, true},
             {"binary insertion", binary_insertion_sort, true},
             {"selection", selection_sort, false},
             {"merge", merge_sort, true},
             {"quick", quick_sort, false},
             {"heap", heap_sort, false},
             {"qsort", qsort, false},
             {"list insertion", list_insertion_sort, true},
             {"list selection", list_selection_sort, false}};

#define SORTS (sizeof sorts / sizeof sorts[0])
#define LARGEST 300

static unsigned long comparisons;

static int compare_keys(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

enum { RANDOM, SORTED, REVERSED, DUPLICATES, ORDERS };

static void fill(item_t *items, int count, int order) {
    random_t random = {124};
    for (int i = 0; i < count; i++) {
        items[i].place = i;
        items[i].key = order == REVERSED ? count - 1 - i : order == DUPLICATES ? random_below(&random, 4) : i;
    }
    for (int i = count - 1; i > 0 && order == RANDOM; i--) {
        int other = random_below(&random, i + 1), key = items[i].key;
        items[i].key = items[other].key;
        items[other].key = key;
    }
}

static unsigned long count_comparisons(sort_t sort, item_t *items, int count) {
    comparisons = 0;
    sort(items, (size_t)count, sizeof *items, compare_keys);
    return comparisons;
}

// Whether the items are the ones that fill() made, each one once, in the order of their keys.
static bool is_sorted_permutation(const item_t *items, const item_t *before, int count) {
    bool seen[LARGEST] = {false};
    for (int i = 0; i < count; i++) {
        int place = items[i].place;
        if (place < 0 || place >= count || seen[place] || items[i].key != before[place].key)
            return false;
        seen[place] = true;
        if (i > 0 && items[i - 1].key > items[i].key)
            return false;
    }
    return true;
}

static bool keeps_equal_items_in_order(const item_t *items, int count) {
    for (int i = 1; i < count; i++)
        if (items[i - 1].key == items[i].key && items[i - 1].place > items[i].place)
            return false;
    return true;
}

// Every sort, on every size up to LARGEST, returns a sorted permutation of its input, and the stable ones
// keep equal items in order. The others do not, in at least one of the inputs, so the table of the README is
// right.
static void test_sorted_permutations(void) {
    for (size_t sort = 0; sort < SORTS; sort++) {
        int wrong = 0, unstable = 0;
        for (int count = 0; count <= LARGEST; count += count < 20 ? 1 : 20) {
            for (int order = 0; order < ORDERS; order++) {
                item_t before[LARGEST + 1], items[LARGEST + 1];
                fill(before, count, order);
                memcpy(items, before, sizeof items);
                sorts[sort].run(items, (size_t)count, sizeof items[0], compare_keys);
                wrong += !is_sorted_permutation(items, before, count);
                unstable += !keeps_equal_items_in_order(items, count);
            }
        }
        if (wrong > 0)
            printf("%s is wrong.\n", sorts[sort].name);
        CHECK(wrong == 0);
        if (sorts[sort].stable || sorts[sort].run == qsort)
            CHECK(sorts[sort].run == qsort || unstable == 0);
        else
            CHECK(unstable > 0);
    }
}

static int inversions(const item_t *items, int count) {
    int pairs = 0;
    for (int i = 0; i < count; i++)
        for (int j = i + 1; j < count; j++)
            pairs += items[i].key > items[j].key;
    return pairs;
}

// The items smaller than every one before them, apart from the first: the ones that move back to the front.
static int new_minima(const item_t *items, int count) {
    int smallest = count > 0 ? items[0].key : 0, found = 0;
    for (int i = 1; i < count; i++) {
        if (items[i].key < smallest) {
            smallest = items[i].key;
            found++;
        }
    }
    return found;
}

// The comparisons that the selection sort of the list makes twice. When the smallest node is the one after
// the position, the two change places and the loop goes on from the node that came back to the position, so
// it looks for the smallest of the same nodes again. The items end up sorted.
static unsigned long repeated_selections(item_t *items, int count) {
    unsigned long repeated = 0;
    for (int position = 0; position < count; position++) {
        int smallest = position;
        for (int at = position + 1; at < count; at++)
            if (items[at].key < items[smallest].key)
                smallest = at;
        if (smallest == position + 1)
            repeated += (unsigned long)(count - 1 - position);
        item_t item = items[position];
        items[position] = items[smallest];
        items[smallest] = item;
    }
    return repeated;
}

// The counts that follow from the code of each sort, whatever the machine. They also show that the
// comparisons of the two sorts of the list, which call no function, are all counted.
static void test_counts(void) {
    for (int count = 2; count <= LARGEST; count += 1 + count / 4) {
        unsigned long n = (unsigned long)count, pairs = n * (n - 1) / 2;
        for (int order = 0; order < ORDERS; order++) {
            item_t items[LARGEST];
            fill(items, count, order);
            unsigned long inverted = (unsigned long)inversions(items, count);
            unsigned long minima = (unsigned long)new_minima(items, count);
            // Each step back undoes an inversion, and one more comparison stops the item, except at the
            // front.
            CHECK(count_comparisons(insertion_sort, items, count) == inverted + n - 1 - minima);
            fill(items, count, order);
            CHECK(count_comparisons(selection_sort, items, count) == pairs);
            fill(items, count, order);
            unsigned long repeated = repeated_selections(items, count);
            fill(items, count, order);
            CHECK(count_comparisons(list_selection_sort, items, count) == pairs + repeated);
            // Its inner loop walks back to the head, and each swap makes it compare the same pair again.
            fill(items, count, order);
            CHECK(count_comparisons(list_insertion_sort, items, count) == pairs + inverted);
            fill(items, count, order);
            CHECK((double)count_comparisons(merge_sort, items, count) <= n * ceil(log2((double)n)));
        }
        item_t items[LARGEST];
        fill(items, count, SORTED);
        CHECK(count_comparisons(quick_sort, items, count) == pairs);
        fill(items, count, REVERSED);
        CHECK(count_comparisons(quick_sort, items, count) == pairs);
    }
}

// The five codes of the examples of ../../../notes/sorting-and-searching.md.
static void test_the_example_of_the_note(void) {
    static const struct {
        sort_t run;
        unsigned long comparisons;
    } examples[] = {{insertion_sort, 6}, {selection_sort, 10}, {merge_sort, 6}, {quick_sort, 6}};
    for (size_t i = 0; i < sizeof examples / sizeof examples[0]; i++) {
        int codes[] = {403, 210, 329, 889, 625}, sorted[] = {210, 329, 403, 625, 889};
        comparisons = 0;
        examples[i].run(codes, 5, sizeof codes[0], compare_keys);
        CHECK(comparisons == examples[i].comparisons);
        CHECK(memcmp(codes, sorted, sizeof codes) == 0);
    }
}

// A search in a range of 2^k - 1 items takes k comparisons, wherever the item goes.
static void test_binary_insertion_counts(void) {
    for (int order = 0; order < ORDERS; order++) {
        item_t items[256];
        unsigned long expected = 0;
        fill(items, 256, order);
        for (int levels = 1; levels <= 8; levels++) {
            int count = 1 << levels; // the last item goes into 2^levels - 1 sorted ones
            fill(items, 256, order);
            unsigned long all = count_comparisons(binary_insertion_sort, items, count);
            fill(items, 256, order);
            expected = count_comparisons(binary_insertion_sort, items, count - 1);
            CHECK(all - expected == (unsigned long)levels);
        }
    }
}

typedef struct {
    int key, place;
    char label[150];
} record_t;

// Records larger than the buffer of the swap move whole.
static void test_records(void) {
    for (size_t sort = 0; sort < SORTS; sort++) {
        static record_t records[100];
        random_t random = {3};
        int wrong = 0;
        for (int i = 0; i < 100; i++) {
            records[i].key = random_below(&random, 50);
            memset(records[i].label, records[i].key, sizeof records[i].label);
        }
        sorts[sort].run(records, 100, sizeof records[0], compare_keys);
        for (int i = 0; i < 100; i++) {
            wrong += i > 0 && records[i - 1].key > records[i].key;
            wrong += records[i].label[0] != records[i].key || records[i].label[149] != records[i].key;
        }
        CHECK(wrong == 0);
    }
}

// Without memory, the merge sort still sorts, and is still stable, and the sorts of the list change nothing.
static void test_no_memory(void) {
    item_t before[50], items[50];
    fill(before, 50, DUPLICATES);
    memcpy(items, before, sizeof items);
    allocations_left = 0;
    merge_sort(items, 50, sizeof items[0], compare_keys);
    CHECK(is_sorted_permutation(items, before, 50) && keeps_equal_items_in_order(items, 50));
    for (int allocations = 0; allocations < 50; allocations += 7) {
        memcpy(items, before, sizeof items);
        allocations_left = allocations;
        list_insertion_sort(items, 50, sizeof items[0], compare_keys);
        CHECK(memcmp(items, before, sizeof items) == 0);
    }
    allocations_left = -1;
}

int main(void) {
    test_sorted_permutations();
    test_counts();
    test_the_example_of_the_note();
    test_binary_insertion_counts();
    test_records();
    test_no_memory();
    return report("sorts");
}
