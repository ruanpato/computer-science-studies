#include "circular_array.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define FIRST_CAPACITY 4

// The address of the slot of a position, which may be the one after the last item when there is room.
static unsigned char *slot_of(const circular_array_t *array, size_t position) {
    return array->slots + (array->head + position) % array->capacity * array->item_size;
}

// Moves the items to a new block with twice the slots, in order from slot 0. The old block can hold them in
// two runs: from the head to its end, and from its start to the last item.
static bool grow(circular_array_t *array) {
    if (array->capacity > SIZE_MAX / 2 / array->item_size)
        return false;
    size_t capacity = array->capacity == 0 ? FIRST_CAPACITY : 2 * array->capacity;
    unsigned char *slots = malloc(capacity * array->item_size);
    if (slots == NULL)
        return false;
    if (array->count > 0) {
        size_t until_end = array->capacity - array->head;
        size_t first_run = array->count < until_end ? array->count : until_end;
        memcpy(slots, slot_of(array, 0), first_run * array->item_size);
        memcpy(slots + first_run * array->item_size, array->slots,
               (array->count - first_run) * array->item_size);
    }
    free(array->slots);
    array->slots = slots;
    array->capacity = capacity;
    array->head = 0;
    return true;
}

bool circular_array_init(circular_array_t *array, size_t item_size, size_t capacity) {
    *array = (circular_array_t){NULL, item_size, capacity, 0, 0};
    if (capacity == 0)
        return true;
    if (capacity <= SIZE_MAX / item_size)
        array->slots = malloc(capacity * item_size);
    if (array->slots == NULL)
        array->capacity = 0;
    return array->slots != NULL;
}

void circular_array_free(circular_array_t *array) {
    free(array->slots);
    *array = (circular_array_t){NULL, array->item_size, 0, 0, 0};
}

bool circular_array_push_back(circular_array_t *array, const void *item) {
    if (array->count == array->capacity && !grow(array))
        return false;
    memcpy(slot_of(array, array->count), item, array->item_size);
    array->count++;
    return true;
}

bool circular_array_push_front(circular_array_t *array, const void *item) {
    if (array->count == array->capacity && !grow(array))
        return false;
    array->head = (array->head == 0 ? array->capacity : array->head) - 1;
    memcpy(slot_of(array, 0), item, array->item_size);
    array->count++;
    return true;
}

bool circular_array_pop_back(circular_array_t *array, void *item) {
    if (array->count == 0)
        return false;
    array->count--;
    if (item != NULL)
        memcpy(item, slot_of(array, array->count), array->item_size);
    return true;
}

bool circular_array_pop_front(circular_array_t *array, void *item) {
    if (array->count == 0)
        return false;
    if (item != NULL)
        memcpy(item, slot_of(array, 0), array->item_size);
    array->head = (array->head + 1) % array->capacity;
    array->count--;
    return true;
}

void *circular_array_at(const circular_array_t *array, size_t position) {
    return position < array->count ? slot_of(array, position) : NULL;
}
