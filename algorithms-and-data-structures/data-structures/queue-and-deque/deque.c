#include "deque.h"

bool deque_init(deque_t *deque, size_t item_size, size_t capacity) {
    return circular_array_init(&deque->items, item_size, capacity);
}

void deque_free(deque_t *deque) {
    circular_array_free(&deque->items);
}

bool deque_push_front(deque_t *deque, const void *item) {
    return circular_array_push_front(&deque->items, item);
}

bool deque_push_back(deque_t *deque, const void *item) {
    return circular_array_push_back(&deque->items, item);
}

bool deque_pop_front(deque_t *deque, void *item) {
    return circular_array_pop_front(&deque->items, item);
}

bool deque_pop_back(deque_t *deque, void *item) {
    return circular_array_pop_back(&deque->items, item);
}

const void *deque_peek_front(const deque_t *deque) {
    return circular_array_at(&deque->items, 0);
}

const void *deque_peek_back(const deque_t *deque) {
    // For an empty deque, count - 1 is the largest size_t, where there is no item either.
    return circular_array_at(&deque->items, deque->items.count - 1);
}

size_t deque_count(const deque_t *deque) {
    return deque->items.count;
}
