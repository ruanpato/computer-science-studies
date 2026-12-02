// A queue on a circular array: items leave in the order in which they arrived, first in, first out.
//
//     queue_t line;
//     int customer = 7;
//     queue_init(&line, sizeof customer, 0);
//     queue_enqueue(&line, &customer);
//     while (queue_dequeue(&line, &customer)) { ... }
//     queue_free(&line);
#ifndef QUEUE_H
#define QUEUE_H

#include "circular_array.h"

typedef struct {
    circular_array_t items;
} queue_t;

// Starts an empty queue of items of item_size bytes, with room for capacity of them before it has to grow.
// Returns false when there is no memory.
bool queue_init(queue_t *queue, size_t item_size, size_t capacity);
void queue_free(queue_t *queue);

// Puts a copy of the item at the back. Returns false, and changes nothing, when there is no memory.
// Amortised O(1).
bool queue_enqueue(queue_t *queue, const void *item);

// Takes the item out of the front and copies it to *item, unless item is NULL. Returns false when the queue
// is empty. O(1).
bool queue_dequeue(queue_t *queue, void *item);

// The address of the item at the front, valid until the next change, or NULL when the queue is empty. O(1).
const void *queue_peek(const queue_t *queue);

size_t queue_count(const queue_t *queue);

#endif
