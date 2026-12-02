// Built without the two replacements, so that malloc and realloc here are the ones of the system.
#include "check_malloc.h"
#include <stdlib.h>

int allocations_left = -1;

void *check_malloc(size_t size);
void *check_realloc(void *block, size_t size);

static int runs_out(void) {
    if (allocations_left > 0)
        allocations_left--;
    else if (allocations_left == 0)
        return 1;
    return 0;
}

void *check_malloc(size_t size) {
    return runs_out() ? NULL : malloc(size);
}

void *check_realloc(void *block, size_t size) {
    return runs_out() ? NULL : realloc(block, size);
}
