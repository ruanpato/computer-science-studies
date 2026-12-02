#include "table.h"
#include "bytes.h"
#include "record.h"
#include "table_files.h"
#include "values.h"
#include <stdlib.h>
#include <string.h>

uint64_t pages_read(const cost_t *cost) {
    return cost->table.reads + cost->values.reads + cost->index.reads;
}

uint64_t pages_written(const cost_t *cost) {
    return cost->table.writes + cost->values.writes + cost->index.writes;
}

static bool has_index(const table_t *table) {
    return table->indexed_column != NO_INDEX;
}

// Every statement starts and ends here. It starts with an empty cache and with the counts at zero.
static void start_statement(database_t *database, table_t *table, cost_t *cost) {
    cache_empty(database->cache);
    table->rows.counts = table->values.counts = table->index.counts = (page_counts_t){0};
    *cost = (cost_t){0};
}

static void end_statement(const table_t *table, cost_t *cost) {
    cost->table = table->rows.counts;
    cost->values = table->values.counts;
    cost->index = table->index.counts;
}

// A change that fails in the middle leaves files that may disagree. The table stops being used, and the next
// time that the database opens, table_check() tells what is wrong, if anything is.
static bool end_change(database_t *database, table_t *table, bool good, cost_t *cost, db_error_t *error) {
    good = good && file_flush(&table->values, error) && file_flush(&table->rows, error) &&
           (!has_index(table) || file_flush(&table->index, error));
    end_statement(table, cost);
    if (!good) {
        fail(&table->problem, "the table %s stopped in the middle of a change. Open it again and check it.",
             table->name);
        cache_empty(database->cache);
    }
    return good;
}

// Conditions

static int compare_texts(const value_t *a, const value_t *b) {
    uint32_t shorter = a->length < b->length ? a->length : b->length;
    int order = shorter == 0 ? 0 : memcmp(a->text, b->text, shorter);
    return order != 0 ? order : (a->length > b->length) - (a->length < b->length);
}

static bool meets(const value_t *value, const condition_t *condition) {
    const value_t *other = &condition->value;
    int order = value->type == TYPE_INTEGER
                    ? (value->integer > other->integer) - (value->integer < other->integer)
                    : compare_texts(value, other);
    switch (condition->comparison) {
    case EQUAL:
        return order == 0;
    case NOT_EQUAL:
        return order != 0;
    case LESS:
        return order < 0;
    case LESS_OR_EQUAL:
        return order <= 0;
    case GREATER:
        return order > 0;
    case GREATER_OR_EQUAL:
        return order >= 0;
    }
    return false;
}

typedef struct {
    int64_t first, last; // an empty range when first comes after last
} range_t;

static range_t range_of(const condition_t *condition) {
    const range_t empty = {INT64_MAX, INT64_MIN};
    int64_t value = condition->value.integer;
    switch (condition->comparison) {
    case EQUAL:
        return (range_t){value, value};
    case LESS:
        return value == INT64_MIN ? empty : (range_t){INT64_MIN, value - 1};
    case LESS_OR_EQUAL:
        return (range_t){INT64_MIN, value};
    case GREATER:
        return value == INT64_MAX ? empty : (range_t){value + 1, INT64_MAX};
    case GREATER_OR_EQUAL:
        return (range_t){value, INT64_MAX};
    case NOT_EQUAL:
        break;
    }
    return (range_t){INT64_MIN, INT64_MAX};
}

// The values of the indexed column that the conditions let through. Returns false when no condition says
// something about it that the index can use.
static bool index_range(const table_t *table, const condition_t *conditions, int count, range_t *range) {
    bool found = false;
    *range = (range_t){INT64_MIN, INT64_MAX};
    for (int i = 0; i < count && has_index(table); i++) {
        if (conditions[i].column != table->indexed_column || conditions[i].comparison == NOT_EQUAL)
            continue;
        range_t one = range_of(&conditions[i]);
        range->first = one.first > range->first ? one.first : range->first;
        range->last = one.last < range->last ? one.last : range->last;
        found = true;
    }
    return found;
}

// Going through the rows

typedef bool (*place_visitor_t)(const value_t *row, const tree_key_t *place, void *context,
                                db_error_t *error);

typedef struct {
    table_t *table;
    const condition_t *conditions;
    int condition_count;
    const bool *wanted; // the columns that visit needs, or NULL for those in the page of rows
    place_visitor_t visit;
    void *context;
    db_error_t *error;
    bool good;
} scan_t;

// A row in a page, with the long texts that were read from their own pages.
typedef struct {
    value_t values[MOST_COLUMNS];
    uint32_t first_pages[MOST_COLUMNS]; // 0 for a value in the row
    char *loaded[MOST_COLUMNS];
} loaded_row_t;

static bool load_value(scan_t *scan, loaded_row_t *row, int column) {
    if (row->first_pages[column] == 0 || row->loaded[column] != NULL)
        return true;
    value_t *value = &row->values[column];
    if (!values_read(&scan->table->values, row->first_pages[column], value->length, &row->loaded[column],
                     scan->error))
        return false;
    value->text = row->loaded[column];
    return true;
}

// Two texts of different lengths are different, and nobody has to read them to know that.
static bool differs_in_length(const value_t *value, const condition_t *condition) {
    return (condition->comparison == EQUAL || condition->comparison == NOT_EQUAL) &&
           value->length != condition->value.length;
}

// Says if a row meets the conditions about the values in the row, or about the long ones. Returns false when
// a long value could not be read.
static bool test_conditions(scan_t *scan, loaded_row_t *row, bool long_values, bool *chosen) {
    for (int i = 0; i < scan->condition_count && *chosen; i++) {
        const condition_t *condition = &scan->conditions[i];
        int column = condition->column;
        if ((row->first_pages[column] != 0) != long_values)
            continue;
        if (long_values && differs_in_length(&row->values[column], condition)) {
            *chosen = condition->comparison == NOT_EQUAL;
            continue;
        }
        if (!load_value(scan, row, column))
            return false;
        *chosen = meets(&row->values[column], condition);
    }
    return true;
}

// The conditions that the page of rows answers go first, so that a long value is read only when it is needed.
static bool visit_row(scan_t *scan, const uint8_t *page, const tree_key_t *place) {
    const table_t *table = scan->table;
    loaded_row_t row = {.loaded = {NULL}};
    if (!table_decode(table, page, place->slot, row.values, row.first_pages))
        return damaged(&table->rows, place->page, "one of its records is not a row of the table",
                       scan->error);
    bool chosen = true;
    bool good = test_conditions(scan, &row, false, &chosen) && test_conditions(scan, &row, true, &chosen);
    for (int i = 0; i < table->column_count && good && chosen && scan->wanted != NULL; i++)
        good = !scan->wanted[i] || load_value(scan, &row, i);
    if (good && chosen)
        good = scan->visit(row.values, place, scan->context, scan->error);
    for (int i = 0; i < table->column_count; i++)
        free(row.loaded[i]);
    return good;
}

static bool full_scan(scan_t *scan) {
    uint8_t page[LARGEST_PAGE];
    paged_file_t *rows = &scan->table->rows;
    for (uint32_t number = 1; number < rows->page_count; number++) {
        if (!file_read(rows, number, ALLOW(PAGE_ROWS), page, scan->error))
            return false;
        for (int slot = 0; slot < page_count(page); slot++) {
            uint32_t length;
            tree_key_t place = {0, number, (uint16_t)slot};
            if (rows_get(page, slot, &length) != NULL && !visit_row(scan, page, &place))
                return false;
        }
    }
    return true;
}

static bool visit_key(const tree_key_t *key, void *context) {
    scan_t *scan = context;
    uint8_t page[LARGEST_PAGE];
    uint32_t length;
    scan->good = file_read(&scan->table->rows, key->page, ALLOW(PAGE_ROWS), page, scan->error);
    if (scan->good && rows_get(page, key->slot, &length) == NULL)
        scan->good = damaged(&scan->table->rows, key->page, "the index points to a row that is not there",
                             scan->error);
    scan->good = scan->good && visit_row(scan, page, key);
    return scan->good;
}

static bool run_scan(scan_t *scan, path_t path, cost_t *cost) {
    range_t range;
    cost->used_index = path == PATH_INDEX_IF_USEFUL &&
                       index_range(scan->table, scan->conditions, scan->condition_count, &range);
    if (!cost->used_index)
        return full_scan(scan);
    scan->good = true;
    return tree_range(&scan->table->index, range.first, range.last, visit_key, scan, scan->error) &&
           scan->good;
}

typedef struct {
    row_visitor_t visit;
    void *context;
    uint64_t rows;
} selection_t;

static bool select_row(const value_t *row, const tree_key_t *place, void *context, db_error_t *error) {
    (void)place;
    selection_t *selection = context;
    selection->rows++;
    return selection->visit(row, selection->context, error);
}

bool table_select(database_t *database, table_t *table, const condition_t *conditions, int condition_count,
                  const bool *wanted, path_t path, row_visitor_t visit, void *context, cost_t *cost,
                  db_error_t *error) {
    selection_t selection = {visit, context, 0};
    scan_t scan = {table, conditions, condition_count, wanted, select_row, &selection, error, true};
    start_statement(database, table, cost);
    bool good = run_scan(&scan, path, cost);
    end_statement(table, cost);
    cost->rows = selection.rows;
    return good;
}

// Changes

// Gives the next page to try for a new row: the first of the list of pages with room, or a new one.
static bool next_page_with_room(paged_file_t *rows, uint32_t *number, uint8_t *page, db_error_t *error) {
    rows->header_changed = true;
    if (rows->first_free == 0) {
        if (!file_append(rows, number, error))
            return false;
        rows_start(page, rows->page_size, *number);
    } else {
        *number = rows->first_free;
        if (!file_read(rows, *number, ALLOW(PAGE_ROWS), page, error))
            return false;
        if (page_level(page) != 1)
            return damaged(rows, *number, "it is in the list of pages with room, and does not know", error);
        rows->first_free = page_link(page);
        page_set_link(page, 0);
        page_set_level(page, 0);
    }
    put_u32(rows->header + HEADER_EXTRA, *number);
    return true;
}

// The page that takes a row is the one that took the last one, until it is full.
static bool add_record(paged_file_t *rows, const uint8_t *record, uint32_t size, tree_key_t *place,
                       db_error_t *error) {
    uint8_t page[LARGEST_PAGE];
    uint32_t number = get_u32(rows->header + HEADER_EXTRA);
    if (number == 0) {
        if (!next_page_with_room(rows, &number, page, error))
            return false;
    } else if (!file_read(rows, number, ALLOW(PAGE_ROWS), page, error)) {
        return false;
    }
    int slot;
    while ((slot = rows_insert(page, rows->page_size, record, size)) < 0)
        if (!file_write(rows, number, page, error) || !next_page_with_room(rows, &number, page, error))
            return false;
    rows->items++;
    rows->header_changed = true;
    place->page = number;
    place->slot = (uint16_t)slot;
    return file_write(rows, number, page, error);
}

static bool insert_row(table_t *table, const value_t *row, db_error_t *error) {
    uint8_t record[LARGEST_PAGE];
    tree_key_t place;
    if (!record_encode(table, row, record, error) ||
        !add_record(&table->rows, record, record_size(table, row), &place, error))
        return false;
    if (!has_index(table))
        return true;
    place.value = row[table->indexed_column].integer;
    return tree_insert(&table->index, &place, error);
}

static bool check_row(const table_t *table, const value_t *row, int number, db_error_t *error) {
    for (int i = 0; i < table->column_count; i++) {
        const column_t *column = &table->columns[i];
        if (row[i].type != column->type)
            return fail(error, "row %d: the column %s is %s, and the value is not", number, column->name,
                        column->type == TYPE_INTEGER ? "an INTEGER" : "a TEXT");
        if (row[i].type == TYPE_TEXT && row[i].length > LONGEST_TEXT)
            return fail(error, "row %d: a text has at most %u bytes", number, LONGEST_TEXT);
    }
    uint32_t size = record_size(table, row);
    if (size > rows_longest_record(table->rows.page_size))
        return fail(error, "row %d takes %u bytes, which do not fit in a page of %u", number, size,
                    table->rows.page_size);
    return true;
}

bool table_insert(database_t *database, table_t *table, const value_t *values, int row_count, cost_t *cost,
                  db_error_t *error) {
    start_statement(database, table, cost);
    for (int i = 0; i < row_count; i++)
        if (!check_row(table, values + (size_t)i * (size_t)table->column_count, i + 1, error))
            return false;
    bool good = true;
    for (int i = 0; i < row_count && good; i++) {
        good = insert_row(table, values + (size_t)i * (size_t)table->column_count, error);
        cost->rows += good;
    }
    return end_change(database, table, good, cost, error);
}

typedef struct {
    tree_key_t *places;
    size_t count, room;
} place_list_t;

static bool remember_place(const value_t *row, const tree_key_t *place, void *context, db_error_t *error) {
    (void)row;
    place_list_t *list = context;
    if (list->count == list->room) {
        size_t room = list->room == 0 ? 64 : 2 * list->room;
        tree_key_t *places = realloc(list->places, room * sizeof *places);
        if (places == NULL)
            return fail(error, "there is not enough memory for the list of rows to delete");
        list->places = places;
        list->room = room;
    }
    list->places[list->count++] = *place;
    return true;
}

// A page that becomes half free goes to the list of pages with room, unless it already takes the next row.
static bool delete_row(table_t *table, const tree_key_t *place, db_error_t *error) {
    paged_file_t *rows = &table->rows;
    uint8_t page[LARGEST_PAGE];
    value_t row[MOST_COLUMNS];
    uint32_t first_pages[MOST_COLUMNS];
    if (!file_read(rows, place->page, ALLOW(PAGE_ROWS), page, error))
        return false;
    if (!table_decode(table, page, place->slot, row, first_pages))
        return damaged(rows, place->page, "one of its records is not a row of the table", error);
    for (int i = 0; i < table->column_count; i++)
        if (first_pages[i] != 0 && !values_free(&table->values, first_pages[i], row[i].length, error))
            return false;
    if (has_index(table)) {
        tree_key_t key = {row[table->indexed_column].integer, place->page, place->slot};
        if (!tree_delete(&table->index, &key, error))
            return false;
    }
    rows_delete(page, rows->page_size, place->slot);
    if (rows_free_bytes(page, rows->page_size) >= rows->page_size / 2 && page_level(page) == 0 &&
        place->page != get_u32(rows->header + HEADER_EXTRA)) {
        page_set_level(page, 1);
        page_set_link(page, rows->first_free);
        rows->first_free = place->page;
    }
    rows->items--;
    rows->header_changed = true;
    return file_write(rows, place->page, page, error);
}

bool table_delete(database_t *database, table_t *table, const condition_t *conditions, int condition_count,
                  path_t path, cost_t *cost, db_error_t *error) {
    place_list_t list = {0};
    scan_t scan = {table, conditions, condition_count, NULL, remember_place, &list, error, true};
    start_statement(database, table, cost);
    if (!run_scan(&scan, path, cost)) {
        free(list.places);
        end_statement(table, cost);
        return false;
    }
    bool good = true;
    for (size_t i = 0; i < list.count && good; i++) {
        good = delete_row(table, &list.places[i], error);
        cost->rows += good;
    }
    free(list.places);
    return end_change(database, table, good, cost, error);
}

typedef struct {
    paged_file_t *index;
    int column;
} indexing_t;

static bool index_row(const value_t *row, const tree_key_t *place, void *context, db_error_t *error) {
    const indexing_t *indexing = context;
    tree_key_t key = *place;
    key.value = row[indexing->column].integer;
    return tree_insert(indexing->index, &key, error);
}

// The header of the table names the column only after the whole index is in its file.
bool table_create_index(database_t *database, table_t *table, int column, cost_t *cost, db_error_t *error) {
    start_statement(database, table, cost);
    if (has_index(table))
        return fail(error, "the table %s already has an index, on %s", table->name,
                    table->columns[table->indexed_column].name);
    if (table->columns[column].type != TYPE_INTEGER)
        return fail(error, "only a column of type INTEGER can have an index, and %s is a TEXT",
                    table->columns[column].name);
    if (!index_create_file(database, table, error))
        return false;
    indexing_t indexing = {&table->index, column};
    scan_t scan = {table, NULL, 0, NULL, index_row, &indexing, error, true};
    bool good = tree_start(&table->index, error) && full_scan(&scan) && file_flush(&table->index, error);
    if (good) {
        table->indexed_column = column;
        cost->rows = table->index.items;
        good = table_write_columns(table, error) && file_flush(&table->rows, error);
    }
    end_statement(table, cost);
    if (!good) {
        table->indexed_column = NO_INDEX;
        table_write_columns(table, &(db_error_t){""}); // what fitted before fits again
        index_remove_file(database, table);
    }
    return good;
}
