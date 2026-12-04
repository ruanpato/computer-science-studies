/* Memory for the arrays, aligned to a cache line. */
#ifndef MEMORY_H
#define MEMORY_H

#include <stddef.h>

/* Room for count items of the given size, filled with zeros, so that the system has handed out all its pages
   before anyone looks at the clock. Ends the program with a message if there is none. Release it with
   free. */
void *allocate(size_t count, size_t size);

#endif
