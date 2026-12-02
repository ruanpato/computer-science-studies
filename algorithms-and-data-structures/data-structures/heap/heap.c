#include "heap.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define FIRST_CAPACITY 4

static unsigned char *item_at(const heap_t *heap, size_t position) {
    return heap->items + position * heap->item_size;
}

// Whether the item at position a has to be above the one at position b.
static bool goes_above(const heap_t *heap, size_t a, size_t b) {
    int order = heap->compare(item_at(heap, a), item_at(heap, b));
    return heap->largest_first ? order > 0 : order < 0;
}

static void swap_items(heap_t *heap, size_t a, size_t b) {
    unsigned char *first = item_at(heap, a), *second = item_at(heap, b), piece[64];
    for (size_t left = heap->item_size; left > 0;) {
        size_t size = left < sizeof piece ? left : sizeof piece;
        memcpy(piece, first, size);
        memcpy(first, second, size);
        memcpy(second, piece, size);
        first += size;
        second += size;
        left -= size;
    }
}

// Moves the item at a position up while it has to be above its parent. At most one comparison per level.
static void sift_up(heap_t *heap, size_t position) {
    while (position > 0) {
        size_t parent = (position - 1) / 2;
        if (!goes_above(heap, position, parent))
            return;
        swap_items(heap, position, parent);
        position = parent;
    }
}

// Moves the item at a position down while one of its children has to be above it. Both subtrees of the
// position are in heap order already. At most two comparisons per level.
static void sift_down(heap_t *heap, size_t position) {
    for (;;) {
        size_t left = 2 * position + 1, right = left + 1, highest = position;
        if (left < heap->count && goes_above(heap, left, highest))
            highest = left;
        if (right < heap->count && goes_above(heap, right, highest))
            highest = right;
        if (highest == position)
            return;
        swap_items(heap, position, highest);
        position = highest;
    }
}

// Puts items in any order into heap order. The second half are leaves, which are heaps of one item, so it
// goes from the last item with a child back to the root.
static void order_items(heap_t *heap) {
    for (size_t position = heap->count / 2; position > 0; position--)
        sift_down(heap, position - 1);
}

// Takes the root out of the heap and leaves it in the position that the heap gives up, just after its last
// item.
static void remove_root(heap_t *heap) {
    heap->count--;
    if (heap->count > 0) {
        swap_items(heap, 0, heap->count);
        sift_down(heap, 0);
    }
}

void heap_init(heap_t *heap, size_t item_size, heap_compare_t compare) {
    *heap = (heap_t){NULL, item_size, 0, 0, compare, false};
}

void heap_free(heap_t *heap) {
    free(heap->items);
    heap_init(heap, heap->item_size, heap->compare);
}

static bool resize(heap_t *heap, size_t capacity) {
    if (capacity > SIZE_MAX / heap->item_size)
        return false;
    unsigned char *items = realloc(heap->items, capacity * heap->item_size);
    if (items == NULL)
        return false;
    heap->items = items;
    heap->capacity = capacity;
    return true;
}

bool heap_build(heap_t *heap, const void *items, size_t count) {
    if (count > heap->capacity && !resize(heap, count))
        return false;
    if (count > 0)
        memcpy(heap->items, items, count * heap->item_size);
    heap->count = count;
    order_items(heap);
    return true;
}

bool heap_insert(heap_t *heap, const void *item) {
    if (heap->count == heap->capacity) {
        if (heap->capacity > SIZE_MAX / 2 ||
            !resize(heap, heap->capacity == 0 ? FIRST_CAPACITY : 2 * heap->capacity))
            return false;
    }
    memcpy(item_at(heap, heap->count), item, heap->item_size);
    heap->count++;
    sift_up(heap, heap->count - 1);
    return true;
}

bool heap_extract_min(heap_t *heap, void *item) {
    if (heap->count == 0)
        return false;
    remove_root(heap);
    if (item != NULL)
        memcpy(item, item_at(heap, heap->count), heap->item_size);
    return true;
}

const void *heap_peek(const heap_t *heap) {
    return heap->count == 0 ? NULL : heap->items;
}

bool heap_is_valid(const heap_t *heap) {
    for (size_t position = 1; position < heap->count; position++)
        if (goes_above(heap, position, (position - 1) / 2))
            return false;
    return true;
}

void heap_sort(void *items, size_t count, size_t item_size, heap_compare_t compare) {
    // A heap over the caller's array, with the largest item at the root. Each root that is removed goes to
    // the position after the items left in the heap, so the array fills up with them from the end.
    heap_t heap = {items, item_size, count, count, compare, true};
    order_items(&heap);
    while (heap.count > 1)
        remove_root(&heap);
}
