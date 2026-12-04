#include "memory.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { CACHE_LINE = 64 };

void *allocate(size_t count, size_t size) {
    void *block = NULL;
    size_t bytes = 0;
    if (count <= (SIZE_MAX - CACHE_LINE) / size) {
        bytes = count * size;
        bytes += CACHE_LINE - bytes % CACHE_LINE; /* a multiple of the line, and never zero */
        block = aligned_alloc(CACHE_LINE, bytes);
    }
    if (block == NULL) {
        fprintf(stderr, "speedup: no memory for %zu items of %zu bytes; try a smaller --size\n", count, size);
        exit(EXIT_FAILURE);
    }
    return memset(block, 0, bytes);
}
