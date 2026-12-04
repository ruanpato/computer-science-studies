/* How a range of items is divided among workers. */
#ifndef SPLIT_H
#define SPLIT_H

#include <stddef.h>

typedef struct {
    size_t first; /* the first item of the part */
    size_t count; /* how many items it has, perhaps none */
} slice;

/* Part number `part` of `total` items divided into `parts` runs of consecutive items. Sizes differ by one at
   most, and the larger parts come first. With more parts than items the last parts are empty. */
static inline slice split(size_t total, size_t parts, size_t part) {
    size_t small = total / parts;
    size_t larger = total % parts; /* how many parts have one item more */
    slice s;
    s.first = part * small + (part < larger ? part : larger);
    s.count = small + (part < larger ? 1 : 0);
    return s;
}

#endif
