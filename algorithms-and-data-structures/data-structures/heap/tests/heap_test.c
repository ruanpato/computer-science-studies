// Unit tests of the heap and of the heap sort. The random ones compare the heap with a sorted array after
// every operation, and heap_sort() with qsort().
#include "../../tests/check.h"
#include "../../tests/check_malloc.h"
#include "../../tests/random.h"
#include "../heap.h"
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define OPERATIONS 20000
#define MODEL_SIZE 200
#define LARGEST_ARRAY 300

static unsigned long comparisons;

static int compare_ints(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

// An empty heap gives nothing, and still works after it was emptied.
static void test_empty(void) {
    heap_t heap;
    int value = 42;
    heap_init(&heap, sizeof value, compare_ints);
    CHECK(heap_peek(&heap) == NULL && !heap_extract_min(&heap, &value) && value == 42 &&
          heap_is_valid(&heap));
    CHECK(heap_insert(&heap, &value) && heap_extract_min(&heap, NULL));
    CHECK(heap_peek(&heap) == NULL && !heap_extract_min(&heap, &value));
    CHECK(heap_build(&heap, NULL, 0) && heap.count == 0);
    heap_free(&heap);
}

// A heap with one item does not compare anything.
static void test_single(void) {
    heap_t heap;
    int value = INT_MIN, out = 0;
    comparisons = 0;
    heap_init(&heap, sizeof value, compare_ints);
    CHECK(heap_insert(&heap, &value) && *(const int *)heap_peek(&heap) == INT_MIN);
    CHECK(heap_extract_min(&heap, &out) && out == INT_MIN && heap.count == 0);
    CHECK(heap_build(&heap, &value, 1) && heap_extract_min(&heap, &out) && out == INT_MIN);
    CHECK(comparisons == 0);
    heap_free(&heap);
}

// A full heap doubles its array, and keeps its items in order.
static void test_full(void) {
    heap_t heap;
    heap_init(&heap, sizeof(int), compare_ints);
    for (int i = 9; i >= 0; i--) {
        bool full = heap.count == heap.capacity;
        size_t capacity = heap.capacity;
        CHECK(heap_insert(&heap, &i) && heap_is_valid(&heap) && *(const int *)heap_peek(&heap) == i);
        CHECK(heap.capacity == (full ? (capacity == 0 ? 4 : 2 * capacity) : capacity));
    }
    for (int i = 0, out; i < 10; i++)
        CHECK(heap_extract_min(&heap, &out) && out == i && heap_is_valid(&heap));
    heap_free(&heap);
}

// Building from n items makes fewer than 2n comparisons, whatever their order; inserting n items in the worst
// order makes about n log2 n.
static void test_build_is_linear(void) {
    enum { COUNT = 4096 };
    static int items[COUNT];
    random_t random = {11};
    heap_t heap;
    heap_init(&heap, sizeof(int), compare_ints);
    for (int order = 0; order < 3; order++) {
        for (int i = 0; i < COUNT; i++)
            items[i] = order == 0 ? i : order == 1 ? COUNT - i : random_below(&random, COUNT);
        comparisons = 0;
        CHECK(heap_build(&heap, items, COUNT) && comparisons < 2 * COUNT);
        CHECK(heap_is_valid(&heap) && heap.count == COUNT);
    }
    heap_free(&heap);
    comparisons = 0;
    for (int i = COUNT; i > 0; i--)
        CHECK(heap_insert(&heap, &i));
    CHECK(comparisons > 9 * COUNT);
    heap_free(&heap);
}

// When there is no memory, the heap keeps what it had.
static void test_no_memory(void) {
    heap_t heap;
    int items[] = {5, 3, 8, 1, 9}, out;
    heap_init(&heap, sizeof(int), compare_ints);
    allocations_left = 1;
    for (int i = 0; i < 4; i++)
        CHECK(heap_insert(&heap, &items[i]));
    CHECK(!heap_insert(&heap, &items[4]) && heap.count == 4 && heap_is_valid(&heap));
    CHECK(!heap_build(&heap, items, 5) && heap.count == 4 && heap_is_valid(&heap));
    CHECK(heap_extract_min(&heap, &out) && out == 1);
    allocations_left = -1;
    heap_free(&heap);
}

// The reference: the same values in ascending order.
typedef struct {
    int items[MODEL_SIZE];
    int count;
} model_t;

static void model_insert(model_t *model, int value) {
    int i = model->count++;
    for (; i > 0 && model->items[i - 1] > value; i--)
        model->items[i] = model->items[i - 1];
    model->items[i] = value;
}

static void test_random_heap(uint32_t seed) {
    random_t random = {seed};
    model_t model = {{0}, 0};
    heap_t heap;
    bool same = true;
    heap_init(&heap, sizeof(int), compare_ints);
    for (int i = 0; i < OPERATIONS && same; i++) {
        int value = -1, choice = random_below(&random, 1000);
        if (choice < 5) { // now and then, a new heap from an array
            int items[MODEL_SIZE];
            model.count = 0;
            for (int count = random_below(&random, MODEL_SIZE); model.count < count;) {
                items[model.count] = random_below(&random, 100);
                model_insert(&model, items[model.count]);
            }
            same = heap_build(&heap, items, (size_t)model.count);
        } else if (model.count < MODEL_SIZE && choice < (i / 500 % 2 == 0 ? 700 : 300)) {
            value = random_below(&random, 100); // few values, so that many are equal
            same = heap_insert(&heap, &value);
            model_insert(&model, value);
        } else {
            same = heap_extract_min(&heap, &value) == (model.count > 0);
            if (model.count > 0) {
                same = same && value == model.items[0];
                model.count--;
                memmove(model.items, model.items + 1, (size_t)model.count * sizeof(int));
            }
        }
        const int *first = heap_peek(&heap);
        same = same && heap_is_valid(&heap) && heap.count == (size_t)model.count;
        same = same && (model.count == 0 ? first == NULL : *first == model.items[0]);
    }
    CHECK(same);
    for (int i = 0, value; i < model.count; i++)
        same = same && heap_extract_min(&heap, &value) && value == model.items[i];
    CHECK(same && heap.count == 0);
    heap_free(&heap);
}

// heap_sort() gives what qsort() gives, for every size up to LARGEST_ARRAY and many or few equal values.
static void test_sort_like_qsort(void) {
    static int mine[LARGEST_ARRAY], reference[LARGEST_ARRAY];
    random_t random = {2025};
    for (size_t count = 0; count <= LARGEST_ARRAY; count++) {
        int range = count % 3 == 0 ? 5 : count % 3 == 1 ? 100 : INT_MAX;
        for (size_t i = 0; i < count; i++)
            mine[i] = reference[i] = random_below(&random, range) - range / 2;
        heap_sort(mine, count, sizeof(int), compare_ints);
        qsort(reference, count, sizeof(int), compare_ints);
        CHECK(memcmp(mine, reference, count * sizeof(int)) == 0);
    }
    for (int i = 0; i < LARGEST_ARRAY; i++)
        mine[i] = reference[i] = i;
    heap_sort(mine, LARGEST_ARRAY, sizeof(int), compare_ints);
    CHECK(memcmp(mine, reference, sizeof mine) == 0);
    for (int i = 0; i < LARGEST_ARRAY; i++)
        mine[i] = LARGEST_ARRAY - 1 - i;
    heap_sort(mine, LARGEST_ARRAY, sizeof(int), compare_ints);
    CHECK(memcmp(mine, reference, sizeof mine) == 0);
}

typedef struct {
    int key;
    char padding[150];
    int copy; // of the key, to see that the whole record moved
} record_t;

static int compare_records(const void *a, const void *b) {
    const record_t *first = a, *second = b;
    return (first->key > second->key) - (first->key < second->key);
}

// Records larger than the buffer of the swap move whole.
static void test_sort_records(void) {
    static record_t records[100];
    random_t random = {3};
    for (int i = 0; i < 100; i++) {
        records[i].key = records[i].copy = random_below(&random, 50);
        memset(records[i].padding, records[i].key, sizeof records[i].padding);
    }
    heap_sort(records, 100, sizeof records[0], compare_records);
    for (int i = 0; i < 100; i++) {
        CHECK(i == 0 || records[i - 1].key <= records[i].key);
        CHECK(records[i].copy == records[i].key && records[i].padding[149] == records[i].key);
    }
}

// The sort allocates nothing.
static void test_sort_in_place(void) {
    int items[] = {3, 1, 2};
    allocations_left = 0;
    heap_sort(items, 3, sizeof items[0], compare_ints);
    allocations_left = -1;
    CHECK(items[0] == 1 && items[1] == 2 && items[2] == 3);
}

int main(void) {
    test_empty();
    test_single();
    test_full();
    test_build_is_linear();
    test_no_memory();
    for (uint32_t seed = 1; seed <= 5; seed++)
        test_random_heap(seed);
    test_sort_like_qsort();
    test_sort_records();
    test_sort_in_place();
    return report("heap");
}
