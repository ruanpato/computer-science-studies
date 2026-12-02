// What database.c does for table.c with the files of one table.
#ifndef TABLE_FILES_H
#define TABLE_FILES_H

#include "table.h"

// Creates the file of the index, in the place of one that a CREATE INDEX that stopped may have left: the
// header of the table does not name that one, so it is not part of the table.
bool index_create_file(const database_t *database, table_t *table, db_error_t *error);

// Closes the file of the index and removes it.
void index_remove_file(const database_t *database, table_t *table);

// Writes the columns, and which one has the index, to the header of the file of rows, or says that they do
// not fit.
bool table_write_columns(table_t *table, db_error_t *error);

#endif
