// Tables, and what can be done with them: create, insert, select, delete, index and check. A database is a
// folder, and a table is up to three files in it:
//
//   films.table    the rows, in pages with slots
//   films.values   the values that are too long for a row
//   films.index    the B+ tree on one INTEGER column, after CREATE INDEX
#ifndef TABLE_H
#define TABLE_H

#include "bplus_tree.h"
#include "paged_file.h"

#define LONGEST_NAME 31
#define MOST_COLUMNS 16
#define NO_INDEX 255
#define LONGEST_TEXT (1u << 24)
#define DEFAULT_PAGE 4096
#define DEFAULT_CACHE 16

typedef enum { TYPE_INTEGER = 1, TYPE_TEXT = 2 } column_type_t;

typedef struct {
    column_type_t type;
    char name[LONGEST_NAME + 1];
} column_t;

// The text of a value is not terminated by a zero.
typedef struct {
    column_type_t type;
    int64_t integer;
    const char *text;
    uint32_t length;
} value_t;

typedef struct {
    char name[LONGEST_NAME + 1];
    int column_count;
    column_t columns[MOST_COLUMNS];
    paged_file_t rows, values, index; // index.descriptor is -1 when the table has no index
    int indexed_column;               // or NO_INDEX
    db_error_t problem;               // why the table cannot be used, or an empty text
} table_t;

typedef struct {
    char *folder;
    uint32_t page_size; // of the tables to create
    page_cache_t *cache;
    table_t **tables; // by name
    int table_count;
} database_t;

typedef enum { EQUAL, NOT_EQUAL, LESS, LESS_OR_EQUAL, GREATER, GREATER_OR_EQUAL } comparison_t;

typedef struct {
    int column;
    comparison_t comparison;
    value_t value; // of the type of the column
} condition_t;

typedef enum { PATH_INDEX_IF_USEFUL, PATH_FULL_SCAN } path_t;

// What a statement did. The counts are only of that statement, which starts with an empty cache.
typedef struct {
    bool used_index;
    uint64_t rows; // selected, inserted or deleted
    page_counts_t table, values, index;
} cost_t;

uint64_t pages_read(const cost_t *cost);
uint64_t pages_written(const cost_t *cost);

// Opens a folder, and creates it when it does not exist. A table whose files are damaged opens too, with its
// problem, so that the others can be used.
bool database_open(database_t *database, const char *folder, uint32_t page_size, int cache_pages,
                   db_error_t *error);
void database_close(database_t *database);

// Changes how many pages the cache keeps.
bool database_set_cache(database_t *database, int pages, db_error_t *error);

// Returns the table, or NULL, with an error, when it does not exist or cannot be used.
table_t *database_table(database_t *database, const char *name, db_error_t *error);

// The position of a column, or -1 with an error.
int table_column(const table_t *table, const char *name, db_error_t *error);

bool table_create(database_t *database, const char *name, const column_t *columns, int column_count,
                  db_error_t *error);

// Builds the index of a column of type INTEGER from the rows of the table. A table has one index.
bool table_create_index(database_t *database, table_t *table, int column, cost_t *cost, db_error_t *error);

// Adds row_count rows, whose values are one after the other in values. When one of them has a value of the
// wrong type or does not fit in a page, none is added.
bool table_insert(database_t *database, table_t *table, const value_t *values, int row_count, cost_t *cost,
                  db_error_t *error);

// Calls visit with each row that meets all the conditions. Only the columns that wanted says are sure to have
// their values: a long text that nobody asked for is not read from its pages. The row is valid during the
// visit. With the index, the rows come in the order of its column. visit returns false, with an error, to
// stop.
typedef bool (*row_visitor_t)(const value_t *row, void *context, db_error_t *error);
bool table_select(database_t *database, table_t *table, const condition_t *conditions, int condition_count,
                  const bool *wanted, path_t path, row_visitor_t visit, void *context, cost_t *cost,
                  db_error_t *error);

// Deletes the rows that meet all the conditions, with their long values and their keys in the index.
bool table_delete(database_t *database, table_t *table, const condition_t *conditions, int condition_count,
                  path_t path, cost_t *cost, db_error_t *error);

// Reads every page of the files of a table, and checks the rules of the pages, of the rows, of the long
// values, of the tree and of the lists of free pages, and that they agree: each page is used once, and the
// index has one key for each row.
bool table_check(database_t *database, table_t *table, cost_t *cost, db_error_t *error);

// Copies the row of a slot of a page that was read. A long text keeps its length, without bytes, and gives
// its first page in first_pages; the other columns get 0 there. Returns false when the record is not a row.
bool table_decode(const table_t *table, const uint8_t *page, int slot, value_t *row, uint32_t *first_pages);

#endif
