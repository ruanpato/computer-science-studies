#include "sorts.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// An array of items of any type, which the sorts see by position.
typedef struct {
    unsigned char *items;
    size_t item_size;
    sort_compare_t compare;
} array_t;

static unsigned char *item_at(const array_t *array, size_t position) {
    return array->items + position * array->item_size;
}

static int compare_at(const array_t *array, size_t first, size_t second) {
    return array->compare(item_at(array, first), item_at(array, second));
}

static void swap_at(const array_t *array, size_t a, size_t b) {
    if (a == b)
        return;
    unsigned char *first = item_at(array, a), *second = item_at(array, b), piece[64];
    for (size_t left = array->item_size; left > 0;) {
        size_t size = left < sizeof piece ? left : sizeof piece;
        memcpy(piece, first, size);
        memcpy(first, second, size);
        memcpy(second, piece, size);
        first += size;
        second += size;
        left -= size;
    }
}

void insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    array_t array = {items, item_size, compare};
    for (size_t next = 1; next < count; next++)
        for (size_t at = next; at > 0 && compare_at(&array, at, at - 1) < 0; at--)
            swap_at(&array, at, at - 1);
}

void binary_insertion_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    array_t array = {items, item_size, compare};
    for (size_t next = 1; next < count; next++) {
        // The place is after every item that is not larger: it is in low..high, and the items before next are
        // sorted.
        size_t low = 0, high = next;
        while (low < high) {
            size_t middle = low + (high - low) / 2;
            if (compare_at(&array, next, middle) < 0)
                high = middle;
            else
                low = middle + 1;
        }
        for (size_t at = next; at > low; at--)
            swap_at(&array, at, at - 1);
    }
}

void selection_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    array_t array = {items, item_size, compare};
    for (size_t position = 0; position + 1 < count; position++) {
        size_t smallest = position;
        for (size_t at = position + 1; at < count; at++)
            if (compare_at(&array, at, smallest) < 0)
                smallest = at;
        swap_at(&array, position, smallest);
    }
}

// Sorts the items from first to last - 1. The other array has room for them.
static void merge_sort_range(const array_t *array, unsigned char *other, size_t first, size_t last) {
    if (last - first < 2)
        return;
    size_t middle = first + (last - first) / 2, size = array->item_size;
    merge_sort_range(array, other, first, middle);
    merge_sort_range(array, other, middle, last);
    size_t left = first, right = middle;
    unsigned char *to = other;
    while (left < middle && right < last) {
        // Between two equal items, the one on the left goes first, which makes the sort stable.
        size_t *from = compare_at(array, right, left) < 0 ? &right : &left;
        memcpy(to, item_at(array, *from), size);
        to += size;
        (*from)++;
    }
    // What is left of the right half is already in its place.
    memcpy(to, item_at(array, left), (middle - left) * size);
    memcpy(item_at(array, first), other, (right - first) * size);
}

void merge_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    if (count < 2)
        return;
    unsigned char *other = count <= SIZE_MAX / item_size ? malloc(count * item_size) : NULL;
    if (other == NULL) {
        insertion_sort(items, count, item_size, compare);
        return;
    }
    array_t array = {items, item_size, compare};
    merge_sort_range(&array, other, 0, count);
    free(other);
}

// Sorts the items from first to last - 1.
static void quick_sort_range(const array_t *array, size_t first, size_t last) {
    if (last - first < 2)
        return;
    size_t pivot = last - 1, middle = first; // the items before middle are not larger than the pivot
    for (size_t at = first; at < pivot; at++)
        if (compare_at(array, at, pivot) <= 0)
            swap_at(array, at, middle++);
    swap_at(array, middle, pivot);
    quick_sort_range(array, first, middle);
    quick_sort_range(array, middle + 1, last);
}

void quick_sort(void *items, size_t count, size_t item_size, sort_compare_t compare) {
    array_t array = {items, item_size, compare};
    quick_sort_range(&array, 0, count);
}
