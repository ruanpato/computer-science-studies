// Memory that runs out when a test asks for it. The unit tests and the structures they test are built with
// malloc and realloc replaced by these two (-Dmalloc=check_malloc -Drealloc=check_realloc, in the Makefile).
#ifndef CHECK_MALLOC_H
#define CHECK_MALLOC_H

// How many more allocations work before every one fails. A negative number, the value at the start, never
// fails.
extern int allocations_left;

#endif
