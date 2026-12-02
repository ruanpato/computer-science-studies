// The values that are too long for a row. Each one is a chain of pages of a file of its own: every page is
// full but the last one, and links to the next. The row keeps the length and the number of the first page.
#ifndef VALUES_H
#define VALUES_H

#include "paged_file.h"

// Stores length bytes, at least 1, and gives the first page of the chain.
bool values_write(paged_file_t *file, const char *bytes, uint32_t length, uint32_t *first, db_error_t *error);

// Copies the length bytes of a value to *bytes, which the caller frees.
bool values_read(paged_file_t *file, uint32_t first, uint32_t length, char **bytes, db_error_t *error);

// Puts the pages of a value in the list of free pages.
bool values_free(paged_file_t *file, uint32_t first, uint32_t length, db_error_t *error);

// Calls visit with the number of each page of a value, and checks the chain. Used by the functions above and
// by the check of a whole table. visit returns false, with an error, to stop.
typedef bool (*value_page_visitor_t)(uint32_t number, const uint8_t *bytes, uint32_t count, void *context,
                                     db_error_t *error);
bool values_walk(paged_file_t *file, uint32_t first, uint32_t length, value_page_visitor_t visit,
                 void *context, db_error_t *error);

#endif
