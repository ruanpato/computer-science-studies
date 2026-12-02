// The check of a whole table: its rows, its long values, its index and its free pages.
#include "table.h"
#include "values.h"
#include <stdlib.h>

typedef struct {
    table_t *table;
    uint8_t *used_values, *used_index; // a byte for each page of those files
    uint64_t rows, long_values, keys;
    db_error_t *error;
    bool good;
} checking_t;

static bool use_value_page(uint32_t number, const uint8_t *bytes, uint32_t count, void *context,
                           db_error_t *error) {
    (void)bytes;
    (void)count;
    checking_t *checking = context;
    if (checking->used_values[number])
        return damaged(&checking->table->values, number, "it is in the file more than once", error);
    checking->used_values[number] = 1;
    return true;
}

static bool check_rows_of(checking_t *checking, uint32_t number, const uint8_t *page) {
    table_t *table = checking->table;
    for (int slot = 0; slot < page_count(page); slot++) {
        value_t row[MOST_COLUMNS];
        uint32_t first_pages[MOST_COLUMNS], length;
        if (rows_get(page, slot, &length) == NULL)
            continue;
        if (!table_decode(table, page, slot, row, first_pages))
            return damaged(&table->rows, number, "one of its records is not a row of the table",
                           checking->error);
        checking->rows++;
        for (int i = 0; i < table->column_count; i++) {
            if (first_pages[i] == 0)
                continue;
            checking->long_values++;
            if (!values_walk(&table->values, first_pages[i], row[i].length, use_value_page, checking,
                             checking->error))
                return false;
        }
    }
    return true;
}

static bool check_rows(checking_t *checking) {
    paged_file_t *rows = &checking->table->rows, *values = &checking->table->values;
    uint8_t page[LARGEST_PAGE];
    uint32_t with_room = 0, listed = 0;
    for (uint32_t number = 1; number < rows->page_count; number++) {
        if (!file_read(rows, number, ALLOW(PAGE_ROWS), page, checking->error) ||
            !check_rows_of(checking, number, page))
            return false;
        if (page_level(page) > 1 || (page_level(page) == 0 && page_link(page) != 0))
            return damaged(rows, number, "it does not know if it is in the list of pages with room",
                           checking->error);
        with_room += page_level(page);
    }
    for (uint32_t number = rows->first_free; number != 0; number = page_link(page)) {
        if (!file_read(rows, number, ALLOW(PAGE_ROWS), page, checking->error))
            return false;
        if (page_level(page) != 1 || ++listed > with_room)
            return damaged(rows, number, "the list of pages with room goes wrong here", checking->error);
    }
    if (listed != with_room)
        return damaged(rows, 0, "a page with room is not in the list", checking->error);
    if (checking->rows != rows->items)
        return damaged(rows, 0, "the file has another number of rows", checking->error);
    if (checking->long_values != values->items)
        return damaged(values, 0, "the file has another number of values", checking->error);
    return true;
}

// Marks the pages of the list of free pages. After that, every page but the header has to be marked.
static bool check_free_pages(paged_file_t *file, uint8_t *used, db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    for (uint32_t number = file->first_free; number != 0; number = page_link(page)) {
        if (!file_read(file, number, ALLOW(PAGE_FREE), page, error))
            return false;
        if (used[number])
            return damaged(file, number, "it is in the file more than once", error);
        used[number] = 1;
    }
    for (uint32_t number = 1; number < file->page_count; number++)
        if (!used[number])
            return damaged(file, number, "nothing uses it, and it is not in the list of free pages", error);
    return true;
}

static bool check_key(const tree_key_t *key, void *context) {
    checking_t *checking = context;
    table_t *table = checking->table;
    uint8_t page[LARGEST_PAGE];
    value_t row[MOST_COLUMNS];
    uint32_t first_pages[MOST_COLUMNS];
    checking->good = file_read(&table->rows, key->page, ALLOW(PAGE_ROWS), page, checking->error);
    if (checking->good && (!table_decode(table, page, key->slot, row, first_pages) ||
                           row[table->indexed_column].integer != key->value))
        checking->good = damaged(&table->rows, key->page, "the index has another value for one of its rows",
                                 checking->error);
    checking->keys++;
    return checking->good;
}

// The keys are different from each other, and each one is the place of a row. With as many keys as rows,
// every row has its key.
static bool check_index(checking_t *checking) {
    paged_file_t *index = &checking->table->index;
    if (!tree_check(index, checking->used_index, checking->error) ||
        !check_free_pages(index, checking->used_index, checking->error) ||
        !tree_range(index, INT64_MIN, INT64_MAX, check_key, checking, checking->error) || !checking->good)
        return false;
    if (checking->keys != checking->rows)
        return damaged(index, 0, "the index has another number of keys than the table has rows",
                       checking->error);
    return true;
}

bool table_check(database_t *database, table_t *table, cost_t *cost, db_error_t *error) {
    cache_empty(database->cache);
    table->rows.counts = table->values.counts = table->index.counts = (page_counts_t){0};
    *cost = (cost_t){0};
    checking_t checking = {.table = table, .error = error, .good = true};
    bool indexed = table->indexed_column != NO_INDEX;
    checking.used_values = calloc(table->values.page_count, 1);
    checking.used_index = calloc(indexed ? table->index.page_count : 1, 1);
    bool good = checking.used_values != NULL && checking.used_index != NULL;
    if (!good)
        fail(error, "there is not enough memory to check the table %s", table->name);
    good = good && check_rows(&checking) && check_free_pages(&table->values, checking.used_values, error) &&
           (!indexed || check_index(&checking));
    free(checking.used_values);
    free(checking.used_index);
    cost->table = table->rows.counts;
    cost->values = table->values.counts;
    cost->index = table->index.counts;
    cost->rows = checking.rows;
    return good;
}
