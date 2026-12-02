// How a row becomes the bytes of a record, and how a record becomes a row again.
//
// A record has the values of the columns in order. An INTEGER takes 8 bytes. A TEXT starts with a byte that
// says where it is: 0 for a text in the record, with 2 bytes for its length and then its bytes, or 1 for a
// text in the file of values, with 4 bytes for its length and 4 for its first page.
#ifndef RECORD_H
#define RECORD_H

#include "table.h"

// The texts of a row go out of it, the longest first, while the row takes more than this part of a page.
#define ROW_SHARE 4

// The bytes that a record takes, after choosing which texts go out of the row.
uint32_t record_size(const table_t *table, const value_t *row);

// The fewest bytes that the longest rows of these columns take, with every text out of the row.
uint32_t record_widest_size(const column_t *columns, int column_count);

// Writes the long texts of a row to the file of values and the record to a buffer.
bool record_encode(table_t *table, const value_t *row, uint8_t *record, db_error_t *error);

#endif
