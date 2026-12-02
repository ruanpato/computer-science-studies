// A double-ended queue on a circular array: items go in and out at both ends. With one end it is a stack, and
// going in at one end and out at the other it is a queue.
#ifndef DEQUE_H
#define DEQUE_H

#include "circular_array.h"

typedef struct {
    circular_array_t items;
} deque_t;

// Starts an empty deque of items of item_size bytes, with room for capacity of them before it has to grow.
// Returns false when there is no memory.
bool deque_init(deque_t *deque, size_t item_size, size_t capacity);
void deque_free(deque_t *deque);

// Put a copy of the item at an end. They return false, and change nothing, when there is no memory.
// Amortised O(1).
bool deque_push_front(deque_t *deque, const void *item);
bool deque_push_back(deque_t *deque, const void *item);

// Take the item out of an end and copy it to *item, unless item is NULL. They return false when the deque is
// empty. O(1).
bool deque_pop_front(deque_t *deque, void *item);
bool deque_pop_back(deque_t *deque, void *item);

// The address of the item at an end, valid until the next change, or NULL when the deque is empty. O(1).
const void *deque_peek_front(const deque_t *deque);
const void *deque_peek_back(const deque_t *deque);

size_t deque_count(const deque_t *deque);

#endif
