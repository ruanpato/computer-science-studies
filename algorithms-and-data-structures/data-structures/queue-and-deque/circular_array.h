// A circular array: count items in a row that may start at any slot and goes on at slot 0 after the last one.
// Both ends can grow and shrink without moving the other items. The queue and the deque are two sets of
// operations over it.
//
// The items are of any type, all of the same size, and are copied in and out. An item given to a function
// must not be inside the array itself, since the array may move when it grows.
#ifndef CIRCULAR_ARRAY_H
#define CIRCULAR_ARRAY_H

#include <stdbool.h>
#include <stddef.h>

typedef struct {
    unsigned char *slots; // capacity slots of item_size bytes each
    size_t item_size;
    size_t capacity;
    size_t head;  // the slot of the first item
    size_t count; // the items in the array; the last one is in slot (head + count - 1) % capacity
} circular_array_t;

// Starts an empty array with room for capacity items, which can be 0. Returns false when there is no memory.
bool circular_array_init(circular_array_t *array, size_t item_size, size_t capacity);
void circular_array_free(circular_array_t *array);

// Adds a copy of the item at an end. A full array first doubles its capacity. Returns false, and changes
// nothing, when there is no memory for that. Amortised O(1); O(n) for the call that grows.
bool circular_array_push_back(circular_array_t *array, const void *item);
bool circular_array_push_front(circular_array_t *array, const void *item);

// Removes the item at an end and copies it to *item, unless item is NULL. Returns false when the array is
// empty. O(1).
bool circular_array_pop_back(circular_array_t *array, void *item);
bool circular_array_pop_front(circular_array_t *array, void *item);

// The address of the item at a position counted from the first one, or NULL when there is none. It is valid
// until the next change of the array. O(1).
void *circular_array_at(const circular_array_t *array, size_t position);

#endif
