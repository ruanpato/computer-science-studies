// Measures, in pages, what the index gives and what it costs, for tables of growing sizes and for ranges of
// growing widths. The numbers are counts and not times, so they are the same on every machine.
#include "src/table.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

enum { BATCH = 1000, LOOKUPS = 200, STORY = 70, BAR = 40 };

static db_error_t error;
static char folder[512];

static void stop(const char *what) {
    fprintf(stderr, "index_costs: %s%s%s\n", what, error.text[0] == '\0' ? "" : ": ", error.text);
    exit(1);
}

static void need(bool good) {
    if (!good)
        stop("a statement failed");
}

// Row number i of a table has this id: i itself, or every number up to count in a mixed order.
static int64_t id_of(int64_t i, int64_t count, bool mixed) {
    return mixed ? i * 7919 % count : i; // 7919 is prime, and no count here is a multiple of it
}

static void insert_rows(database_t *database, table_t *table, int64_t first, int rows, int64_t count,
                        bool mixed, cost_t *cost) {
    static value_t values[2 * BATCH];
    static const char story[STORY + 1] =
        "Somebody forgot this on the bus to Atlantis and says that it is magic.";
    for (int i = 0; i < rows; i++) {
        values[2 * i] = (value_t){.type = TYPE_INTEGER, .integer = id_of(first + i, count, mixed)};
        values[2 * i + 1] = (value_t){.type = TYPE_TEXT, .text = story, .length = STORY};
    }
    need(table_insert(database, table, values, rows, cost, &error));
}

// Makes a table with count rows, and gives how many pages were written for each row.
static table_t *make_table(database_t *database, const char *name, int64_t count, bool index, bool mixed,
                           double *written) {
    const column_t columns[] = {{TYPE_INTEGER, "id"}, {TYPE_TEXT, "story"}};
    uint64_t total = 0;
    cost_t cost;
    need(table_create(database, name, columns, 2, &error));
    table_t *table = database_table(database, name, &error);
    need(table != NULL && (!index || table_create_index(database, table, 0, &cost, &error)));
    for (int64_t first = 0; first < count; first += BATCH) {
        insert_rows(database, table, first, count - first < BATCH ? (int)(count - first) : BATCH, count,
                    mixed, &cost);
        total += pages_written(&cost);
    }
    *written = (double)total / (double)count;
    return table;
}

static bool ignore_row(const value_t *row, void *context, db_error_t *no_error) {
    (void)row;
    (void)context;
    (void)no_error;
    return true;
}

static uint64_t select_range(database_t *database, table_t *table, int64_t first, int64_t last, path_t path) {
    const bool wanted[] = {true, true};
    condition_t range[] = {{0, GREATER_OR_EQUAL, {.type = TYPE_INTEGER, .integer = first}},
                           {0, LESS_OR_EQUAL, {.type = TYPE_INTEGER, .integer = last}}};
    cost_t cost;
    need(table_select(database, table, range, 2, wanted, path, ignore_row, NULL, &cost, &error));
    if (cost.rows != (uint64_t)(last - first + 1) || cost.used_index != (path == PATH_INDEX_IF_USEFUL))
        stop("a range found another number of rows");
    return pages_read(&cost);
}

static int levels_of(table_t *table) {
    uint8_t root[LARGEST_PAGE];
    need(file_read(&table->index, tree_root(&table->index), ALLOW(PAGE_LEAF) | ALLOW(PAGE_INNER), root,
                   &error));
    return page_level(root) + 1;
}

typedef struct {
    int64_t rows;
    uint32_t table_pages, index_pages;
    int levels;
    double lookup_scan, lookup_index;  // pages read for one row
    double load_plain, load_index;     // pages written for each row, 1000 at a time
    double insert_plain, insert_index; // pages read and written for one row alone
} size_costs_t;

static double insert_cost(database_t *database, table_t *table, int64_t count) {
    uint64_t total = 0;
    cost_t cost;
    for (int i = 0; i < LOOKUPS; i++) {
        insert_rows(database, table, i * 31, 1, count, true, &cost);
        total += pages_read(&cost) + pages_written(&cost);
    }
    return (double)total / LOOKUPS;
}

static size_costs_t measure_size(int64_t rows) {
    database_t database;
    size_costs_t costs = {.rows = rows};
    char name[16];
    uint64_t total = 0;
    need(database_open(&database, folder, DEFAULT_PAGE, DEFAULT_CACHE, &error));
    snprintf(name, sizeof name, "i%" PRId64, rows);
    table_t *table = make_table(&database, name, rows, true, true, &costs.load_index);
    costs.table_pages = table->rows.page_count - 1;
    costs.index_pages = table->index.page_count - 1;
    costs.levels = levels_of(table);
    for (int i = 0; i < LOOKUPS; i++) {
        int64_t id = i * 104729 % rows; // another prime
        uint64_t pages = select_range(&database, table, id, id, PATH_INDEX_IF_USEFUL);
        if (pages > (uint64_t)costs.levels + 2)
            stop("a lookup read more than the levels of the tree, one leaf more and the page of the row");
        total += pages;
    }
    costs.lookup_index = (double)total / LOOKUPS;
    costs.lookup_scan = (double)select_range(&database, table, rows / 2, rows / 2, PATH_FULL_SCAN);
    if (costs.lookup_scan != (double)costs.table_pages)
        stop("a full scan did not read each page of the table once");
    snprintf(name, sizeof name, "p%" PRId64, rows);
    table_t *plain = make_table(&database, name, rows, false, true, &costs.load_plain);
    costs.insert_index = insert_cost(&database, table, rows);
    costs.insert_plain = insert_cost(&database, plain, rows);
    database_close(&database);
    return costs;
}

// A bar with one character for each part of a scale that multiplies by 10.
static void print_bar(double value, double largest, char mark) {
    double log_value = 0, log_largest = 0;
    for (; value >= 1.2589254; value /= 1.2589254) // the tenth root of 10
        log_value++;
    for (; largest >= 1.2589254; largest /= 1.2589254)
        log_largest++;
    int length = 1 + (int)(log_value * (BAR - 1) / (log_largest < 1 ? 1 : log_largest));
    for (int i = 0; i < length; i++)
        putchar(mark);
}

static void print_sizes(const size_costs_t *costs, int count) {
    printf("Pages read to find one row by its id, in pages of %d bytes, with a cache of %d pages that starts "
           "empty:\n\n"
           "    rows  table pages  index pages  levels  full scan  index\n",
           DEFAULT_PAGE, DEFAULT_CACHE);
    for (int i = 0; i < count; i++)
        printf("%8" PRId64 "  %11u  %11u  %6d  %9.0f  %5.2f\n", costs[i].rows, costs[i].table_pages,
               costs[i].index_pages, costs[i].levels, costs[i].lookup_scan, costs[i].lookup_index);
    printf("\nThe same, as bars on a scale where each 10 times more is the same length:\n\n");
    for (int i = 0; i < count; i++) {
        printf("%8" PRId64 "  scan  ", costs[i].rows);
        print_bar(costs[i].lookup_scan, costs[count - 1].lookup_scan, '#');
        printf(" %.0f\n          index ", costs[i].lookup_scan);
        print_bar(costs[i].lookup_index, costs[count - 1].lookup_scan, '=');
        printf(" %.2f\n", costs[i].lookup_index);
    }
    printf("\nWhat the index costs when rows come in a mixed order. Loading %d rows in each INSERT, pages "
           "written for\n"
           "each row; and with one row in each INSERT, pages read and written:\n\n"
           "    rows  load, no index  load, index  one row, no index  one row, index\n",
           BATCH);
    for (int i = 0; i < count; i++)
        printf("%8" PRId64 "  %14.3f  %11.3f  %17.2f  %14.2f\n", costs[i].rows, costs[i].load_plain,
               costs[i].load_index, costs[i].insert_plain, costs[i].insert_index);
}

// Ranges from one row to all of them, in a table whose rows are in the order of their ids and in one where
// they are in a mixed order.
static void print_ranges(int64_t rows, bool csv) {
    static const double parts[] = {0.0001, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.25, 0.5, 1};
    database_t database;
    double written;
    need(database_open(&database, folder, DEFAULT_PAGE, DEFAULT_CACHE, &error));
    table_t *mixed = make_table(&database, "mixed", rows, true, true, &written);
    table_t *ordered = make_table(&database, "ordered", rows, true, false, &written);
    uint64_t scan = select_range(&database, mixed, 0, rows - 1, PATH_FULL_SCAN);
    if (csv)
        printf("\nrange_rows,table_rows,full_scan,index_mixed_rows,index_ordered_rows\n");
    else
        printf("\nPages read by a range of ids in a table of %" PRId64
               " rows. The index gives the rows in the order of "
               "their\nids, and reading them costs little only when their pages are in that order too:\n\n"
               "  rows found  full scan  index, mixed rows  index, ordered rows\n",
               rows);
    for (size_t i = 0; i < sizeof parts / sizeof parts[0]; i++) {
        int64_t found = (int64_t)((double)rows * parts[i] + 0.5);
        if (found < 1)
            continue;
        int64_t first = (rows - found) / 2;
        uint64_t in_mixed = select_range(&database, mixed, first, first + found - 1, PATH_INDEX_IF_USEFUL);
        uint64_t in_ordered =
            select_range(&database, ordered, first, first + found - 1, PATH_INDEX_IF_USEFUL);
        if (csv)
            printf("%" PRId64 ",%" PRId64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 "\n", found, rows, scan,
                   in_mixed, in_ordered);
        else
            printf("  %10" PRId64 "  %9" PRIu64 "  %17" PRIu64 "  %19" PRIu64 "%s\n", found, scan, in_mixed,
                   in_ordered, in_mixed > scan ? "   the full scan is better for mixed rows" : "");
    }
    database_close(&database);
}

static void print_csv(const size_costs_t *costs, int count) {
    printf("rows,table_pages,index_pages,levels,lookup_read_scan,lookup_read_index,load_written_no_index,"
           "load_written_index,insert_pages_no_index,insert_pages_index\n");
    for (int i = 0; i < count; i++)
        printf("%" PRId64 ",%u,%u,%d,%.0f,%.3f,%.3f,%.3f,%.3f,%.3f\n", costs[i].rows, costs[i].table_pages,
               costs[i].index_pages, costs[i].levels, costs[i].lookup_scan, costs[i].lookup_index,
               costs[i].load_plain, costs[i].load_index, costs[i].insert_plain, costs[i].insert_index);
}

static void remove_files(void) {
    static const char *const extensions[] = {"table", "values", "index"};
    database_t database;
    char path[1024];
    if (!database_open(&database, folder, DEFAULT_PAGE, DEFAULT_CACHE, &error))
        return;
    for (int i = 0; i < database.table_count; i++)
        for (int j = 0; j < 3; j++) {
            snprintf(path, sizeof path, "%s/%s.%s", folder, database.tables[i]->name, extensions[j]);
            unlink(path);
        }
    database_close(&database);
    rmdir(folder);
}

int main(int argc, char **argv) {
    static const int64_t sizes[] = {100, 1000, 10000, 100000};
    size_costs_t costs[4];
    bool small = false, csv = false;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--small") == 0)
            small = true;
        else if (strcmp(argv[i], "--csv") == 0)
            csv = true;
        else {
            printf("usage: index_costs [--small] [--csv]\n\n"
                   "Counts the pages that a lookup, a range and an insertion read and write, with the index "
                   "and\n"
                   "without it.\n\n"
                   "  --small   up to 1,000 rows instead of 100,000\n"
                   "  --csv     the numbers with commas between them\n");
            return strcmp(argv[i], "--help") == 0 ? 0 : 2;
        }
    }
    const char *parent = getenv("TMPDIR");
    snprintf(folder, sizeof folder, "%s/index_costs_XXXXXX", parent == NULL ? "/tmp" : parent);
    if (mkdtemp(folder) == NULL) {
        perror(folder);
        return 1;
    }
    atexit(remove_files);
    int count = small ? 2 : 4;
    for (int i = 0; i < count; i++)
        costs[i] = measure_size(sizes[i]);
    if (csv)
        print_csv(costs, count);
    else
        print_sizes(costs, count);
    print_ranges(small ? 1000 : 20000, csv);
    return 0;
}
