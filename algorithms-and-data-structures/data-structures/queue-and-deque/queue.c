#include "queue.h"

bool queue_init(queue_t *queue, size_t item_size, size_t capacity) {
    return circular_array_init(&queue->items, item_size, capacity);
}

void queue_free(queue_t *queue) {
    circular_array_free(&queue->items);
}

bool queue_enqueue(queue_t *queue, const void *item) {
    return circular_array_push_back(&queue->items, item);
}

bool queue_dequeue(queue_t *queue, void *item) {
    return circular_array_pop_front(&queue->items, item);
}

const void *queue_peek(const queue_t *queue) {
    return circular_array_at(&queue->items, 0);
}

size_t queue_count(const queue_t *queue) {
    return queue->items.count;
}
