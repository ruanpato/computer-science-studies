// A priority queue on a binary min-heap, and a heap sort on the same heap.
//
// A heap is a binary tree with every level full, except the last one, which is filled from the left, and with
// no item smaller than its parent. It needs no pointers: the items are in an array, level by level, and the
// children of the item at position i are at 2i + 1 and 2i + 2. The smallest item is at position 0.
//
// The items are of any type, all of the same size, and are copied in and out. The order comes from a
// comparison function like the one of qsort(): negative when the first item goes before the second one, 0
// when neither goes first, positive when it goes after.
#ifndef HEAP_H
#define HEAP_H

#include <stdbool.h>
#include <stddef.h>

typedef int (*heap_compare_t)(const void *first, const void *second);

typedef struct {
    unsigned char *items; // capacity items of item_size bytes each, of which the first count are in use
    size_t item_size;
    size_t capacity;
    size_t count;
    heap_compare_t compare;
    bool largest_first; // the order of heap_sort(), with the largest item at position 0
} heap_t;

// Starts an empty heap. It allocates nothing until the first item.
void heap_init(heap_t *heap, size_t item_size, heap_compare_t compare);
void heap_free(heap_t *heap);

// Replaces the items of the heap with copies of count items in any order, and puts them in heap order from
// the bottom up. The items must not be those of the heap itself. Returns false, and changes nothing, when
// there is no memory. O(n).
bool heap_build(heap_t *heap, const void *items, size_t count);

// Adds a copy of an item that is not inside the heap. Returns false, and changes nothing, when there is no
// memory. O(log n), besides the calls that double the array.
bool heap_insert(heap_t *heap, const void *item);

// Removes the smallest item and copies it to *item, unless item is NULL. Returns false when the heap is
// empty. Items that compare equal come out in no particular order. O(log n).
bool heap_extract_min(heap_t *heap, void *item);

// The address of the smallest item, valid until the next change, or NULL when the heap is empty. O(1).
const void *heap_peek(const heap_t *heap);

// Whether no item goes before its parent. The tests call it after every operation. O(n).
bool heap_is_valid(const heap_t *heap);

// Sorts an array in place, in the order of the comparison function. It takes the same arguments as qsort(),
// needs no memory besides the array and is not stable. O(n log n) in every case.
void heap_sort(void *items, size_t count, size_t item_size, heap_compare_t compare);

#endif
