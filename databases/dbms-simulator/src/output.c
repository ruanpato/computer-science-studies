#include "output.h"
#include "bytes.h"
#include "values.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static bool colors = false;

void output_start(bool allow_colors) {
    const char *no_color = getenv("NO_COLOR"), *term = getenv("TERM");
    colors = allow_colors && isatty(STDOUT_FILENO) && (no_color == NULL || *no_color == '\0') &&
             (term == NULL || strcmp(term, "dumb") != 0);
}

const char *color_on(color_t color) {
    static const char *const sequences[] = {"",           "\033[1;31m", "\033[1;32m", "\033[1;33m",
                                            "\033[1;34m", "\033[1;35m", "\033[1;36m", "\033[90m"};
    return colors ? sequences[color] : "";
}

const char *color_off(void) {
    return colors ? "\033[0m" : "";
}

// The characters of a UTF-8 text: the bytes that do not continue another one.
static int characters(const char *text) {
    int count = 0;
    for (; *text != '\0'; text++)
        count += (*text & 0xC0) != 0x80;
    return count;
}

bool grid_add(grid_t *grid, const char *cell) {
    if (grid->cell_count == grid->room) {
        size_t room = grid->room == 0 ? 64 : 2 * grid->room;
        char **cells = realloc(grid->cells, room * sizeof *cells);
        if (cells == NULL)
            return false;
        grid->cells = cells;
        grid->room = room;
    }
    char *copy = malloc(strlen(cell) + 1);
    if (copy == NULL)
        return false;
    grid->cells[grid->cell_count++] = strcpy(copy, cell);
    return true;
}

bool grid_add_number(grid_t *grid, int64_t number) {
    char digits[24];
    snprintf(digits, sizeof digits, "%" PRId64, number);
    return grid_add(grid, digits);
}

void grid_free(grid_t *grid) {
    for (size_t i = 0; i < grid->cell_count; i++)
        free(grid->cells[i]);
    free(grid->cells);
    grid->cells = NULL;
    grid->cell_count = grid->room = 0;
}

static void print_spaces(int count) {
    printf("%*s", count, "");
}

static void print_cell(const grid_t *grid, int column, const char *cell, int width) {
    int spaces = width - characters(cell);
    if (column > 0)
        print_spaces(2);
    if (grid->to_the_right[column])
        print_spaces(spaces);
    printf("%s", cell);
    if (!grid->to_the_right[column] && column + 1 < grid->column_count)
        print_spaces(spaces);
}

void grid_print(grid_t *grid) {
    int widths[MOST_COLUMNS];
    for (int i = 0; i < grid->column_count; i++)
        widths[i] = characters(grid->titles[i]);
    for (size_t i = 0; i < grid->cell_count; i++) {
        int width = characters(grid->cells[i]), column = (int)(i % (size_t)grid->column_count);
        if (width > widths[column])
            widths[column] = width;
    }
    printf("%s", color_on(CYAN));
    for (int i = 0; i < grid->column_count; i++)
        print_cell(grid, i, grid->titles[i], widths[i]);
    printf("%s\n", color_off());
    for (size_t i = 0; i < grid->cell_count; i++) {
        int column = (int)(i % (size_t)grid->column_count);
        print_cell(grid, column, grid->cells[i], widths[column]);
        if (column + 1 == grid->column_count)
            printf("\n");
    }
    grid_free(grid);
}

char *show_value(const value_t *value, int width) {
    char tail[40] = "";
    if (value->type == TYPE_INTEGER) {
        snprintf(tail, sizeof tail, "%" PRId64, value->integer);
        char *digits = malloc(strlen(tail) + 1);
        return digits == NULL ? NULL : strcpy(digits, tail);
    }
    uint32_t length = 0;
    int shown = 0;
    while (length < value->length) {
        bool starts = (value->text[length] & 0xC0) != 0x80;
        if (starts && width > 0 && shown == width)
            break;
        shown += starts;
        length++;
    }
    if (length < value->length)
        snprintf(tail, sizeof tail, "... (%u bytes)", value->length);
    char *text = malloc((size_t)length + sizeof tail);
    if (text == NULL)
        return NULL;
    for (uint32_t i = 0; i < length; i++) {
        unsigned char c = (unsigned char)value->text[i];
        text[i] = c < 0x20 || c == 0x7F ? ' ' : (char)c;
    }
    strcpy(text + length, tail);
    return text;
}

static void print_counts(const char *title, uint64_t total, uint64_t index, uint64_t table, uint64_t values) {
    printf("%s%" PRIu64 "%s", title, total, color_off());
    if (total > 0)
        printf(" (%" PRIu64 " index, %" PRIu64 " table, %" PRIu64 " values)", index, table, values);
}

void print_cost(const table_t *table, const cost_t *cost, const char *what) {
    uint64_t requests = cost->index.requests + cost->table.requests + cost->values.requests;
    char title[64];
    printf("%s%" PRIu64 " %s %s", color_on(GREY), cost->rows, cost->rows == 1 ? "row" : "rows", what);
    if (cost->used_index)
        printf(", by the index on %s", table->columns[table->indexed_column].name);
    printf(".%s\n", color_off());
    snprintf(title, sizeof title, "%spages read: ", color_on(YELLOW));
    print_counts(title, pages_read(cost), cost->index.reads, cost->table.reads, cost->values.reads);
    printf(", found in the cache: %" PRIu64, requests - pages_read(cost));
    if (pages_written(cost) > 0) {
        snprintf(title, sizeof title, ", %swritten: ", color_on(MAGENTA));
        print_counts(title, pages_written(cost), cost->index.writes, cost->table.writes, cost->values.writes);
    }
    printf("\n");
}

// The map of a page: 64 characters, each one for the same number of bytes.
#define MAP_CELLS 64

typedef struct {
    char cells[MAP_CELLS];
    color_t colors[MAP_CELLS];
    uint32_t page_size;
} map_t;

static void map_fill(map_t *map, uint32_t from, uint32_t to, char mark, color_t color) {
    uint32_t bytes = map->page_size / MAP_CELLS;
    for (uint32_t cell = from / bytes; cell * bytes < to; cell++) {
        map->cells[cell] = mark;
        map->colors[cell] = color;
    }
}

static void map_print(const map_t *map) {
    printf("  [");
    for (int i = 0; i < MAP_CELLS; i++)
        printf("%s%c%s", color_on(map->colors[i]), map->cells[i], color_off());
    printf("]  %u bytes each\n", map->page_size / MAP_CELLS);
}

static bool draw_rows(const table_t *table, const uint8_t *page, map_t *map, db_error_t *error) {
    static const color_t record_colors[] = {GREEN, BLUE, MAGENTA, RED};
    static const char *const titles[] = {"slot", "offset", "bytes", "row"};
    static const bool to_the_right[] = {true, true, true, false};
    grid_t grid = {.column_count = 4, .titles = titles, .to_the_right = to_the_right};
    uint32_t slots_end = ROWS_SLOTS + (uint32_t)page_count(page) * ROWS_SLOT_SIZE, length;
    bool good = true;
    map_fill(map, PAGE_HEADER, slots_end, 'S', CYAN);
    for (int slot = 0; slot < page_count(page) && good; slot++) {
        const uint8_t *record = rows_get(page, slot, &length);
        good = grid_add_number(&grid, slot);
        if (record == NULL) {
            good = good && grid_add(&grid, "-") && grid_add(&grid, "-") && grid_add(&grid, "empty");
            continue;
        }
        uint32_t offset = (uint32_t)(record - page), first_pages[MOST_COLUMNS];
        map_fill(map, offset, offset + length, (char)('a' + slot % 26), record_colors[slot % 4]);
        value_t row[MOST_COLUMNS];
        char line[256] = "";
        size_t used = 0;
        bool decoded = table_decode(table, page, slot, row, first_pages);
        for (int i = 0; decoded && i < table->column_count && used < sizeof line; i++) {
            const char *comma = i > 0 ? ", " : "";
            if (first_pages[i] != 0) {
                used += (size_t)snprintf(line + used, sizeof line - used,
                                         "%s<%u bytes from page %u of %s.values>", comma, row[i].length,
                                         first_pages[i], table->name);
                continue;
            }
            char *text = show_value(&row[i], 24);
            used +=
                (size_t)snprintf(line + used, sizeof line - used, "%s%s", comma, text == NULL ? "" : text);
            free(text);
        }
        good = good && grid_add_number(&grid, offset) && grid_add_number(&grid, length) &&
               grid_add(&grid, decoded ? line : "not a row of the table");
    }
    map_fill(map, 0, PAGE_HEADER, 'H', GREY);
    if (!good) {
        grid_free(&grid);
        return fail(error, "there is not enough memory to draw the page");
    }
    printf(", rows: %u slots, %u bytes free%s\n", page_count(page), rows_free_bytes(page, map->page_size),
           page_level(page) == 1 ? ", in the list of pages with room" : "");
    map_print(map);
    printf("  H header, S slots, . free, a to z the records of the slots 0 to 25 and again\n");
    grid_print(&grid);
    return true;
}

static void print_key(const tree_key_t *key) {
    printf("%" PRId64 "%s:%u.%u%s", key->value, color_on(GREY), key->page, key->slot, color_off());
}

static void draw_tree_page(const uint8_t *page, map_t *map) {
    bool leaf = page_type(page) == PAGE_LEAF;
    uint32_t size = leaf ? TREE_KEY_SIZE : TREE_PAIR_SIZE, start = PAGE_HEADER + (leaf ? 0 : TREE_CHILD_SIZE);
    for (int i = 0; i < page_count(page); i++)
        map_fill(map, start + (uint32_t)i * size, start + (uint32_t)(i + 1) * size, (char)('a' + i % 26),
                 i % 2 == 0 ? GREEN : BLUE);
    if (!leaf)
        map_fill(map, PAGE_HEADER, PAGE_HEADER + TREE_CHILD_SIZE, 'C', CYAN);
    map_fill(map, 0, PAGE_HEADER, 'H', GREY);
    printf(", %s of the tree, on level %u, with %u of at most %u keys", leaf ? "a leaf" : "an inner page",
           page_level(page), page_count(page),
           leaf ? leaf_most_keys(map->page_size) : inner_most_keys(map->page_size));
    if (leaf && page_link(page) != 0)
        printf(", next leaf: page %u", page_link(page));
    printf("\n");
    map_print(map);
    printf("  H header, %s. free, a to z the keys%s; a key is value:page.slot\n",
           leaf ? "" : "C first child, ", leaf ? "" : " with the child after each one");
    for (int i = 0; i < page_count(page); i++) {
        tree_key_t key = tree_key_at(page, i);
        if (!leaf && i == 0)
            printf("  page %u", tree_child_at(page, 0));
        printf(leaf ? "  " : "  | ");
        print_key(&key);
        if (!leaf)
            printf(" |  page %u", tree_child_at(page, i + 1));
    }
    printf("\n");
}

static void draw_value_page(const uint8_t *page, map_t *map) {
    map_fill(map, PAGE_HEADER, PAGE_HEADER + page_count(page), 'v', GREEN);
    map_fill(map, 0, PAGE_HEADER, 'H', GREY);
    printf(", part of a long value: %u bytes, ", page_count(page));
    if (page_link(page) != 0)
        printf("which go on in page %u\n", page_link(page));
    else
        printf("the last ones\n");
    map_print(map);
    value_t start = {.type = TYPE_TEXT, .text = (const char *)page + PAGE_HEADER, .length = page_count(page)};
    char *text = show_value(&start, 60);
    printf("  H header, v value, . free\n  %s\n", text == NULL ? "" : text);
    free(text);
}

bool draw_page(database_t *database, table_t *table, file_kind_t kind, uint32_t number, db_error_t *error) {
    static const char *const extensions[] = {"", "table", "values", "index"};
    paged_file_t *file = kind == FILE_ROWS     ? &table->rows
                         : kind == FILE_VALUES ? &table->values
                                               : &table->index;
    uint8_t page[LARGEST_PAGE];
    if (file->descriptor < 0)
        return fail(error, "the table %s has no index", table->name);
    if (file->page_count == 1)
        return fail(error, "%s.%s has no pages yet, besides its header", table->name, extensions[kind]);
    if (number == 0 || number >= file->page_count)
        return fail(error, "%s.%s has pages from 1 to %u, besides its header", table->name, extensions[kind],
                    file->page_count - 1);
    cache_empty(database->cache);
    unsigned any =
        ALLOW(PAGE_ROWS) | ALLOW(PAGE_VALUE) | ALLOW(PAGE_LEAF) | ALLOW(PAGE_INNER) | ALLOW(PAGE_FREE);
    if (!file_read(file, number, any, page, error))
        return false;
    map_t map = {.page_size = file->page_size};
    memset(map.cells, '.', sizeof map.cells);
    printf("page %u of %s.%s, %u bytes", number, table->name, extensions[kind], file->page_size);
    switch (page_type(page)) {
    case PAGE_ROWS:
        return draw_rows(table, page, &map, error);
    case PAGE_LEAF:
    case PAGE_INNER:
        draw_tree_page(page, &map);
        return true;
    case PAGE_VALUE:
        draw_value_page(page, &map);
        return true;
    default:
        printf(", free. ");
        if (page_link(page) != 0)
            printf("The next free one is page %u.\n", page_link(page));
        else
            printf("It is the last one of the list.\n");
        return true;
    }
}

// The pages of a level that draw_tree() shows, and the keys of a page.
enum { SHOWN_PAGES = 8, SHOWN_KEYS = 8 };

typedef struct {
    int level; // of the page before this one
    uint32_t pages;
} tree_drawing_t;

static void end_level(const tree_drawing_t *drawing) {
    if (drawing->pages > SHOWN_PAGES)
        printf("    ... and %u pages more\n", drawing->pages - SHOWN_PAGES);
}

static void draw_node(uint32_t number, const uint8_t *page, void *context) {
    tree_drawing_t *drawing = context;
    if (page_level(page) != drawing->level) {
        end_level(drawing);
        *drawing = (tree_drawing_t){page_level(page), 0};
        printf("  %slevel %u%s%s\n", color_on(CYAN), page_level(page),
               page_level(page) == 0 ? ", the leaves" : "", color_off());
    }
    if (++drawing->pages > SHOWN_PAGES)
        return;
    printf("    page %-4u", number);
    for (int i = 0; i < page_count(page) && i < SHOWN_KEYS; i++) {
        tree_key_t key = tree_key_at(page, i);
        printf(page_type(page) == PAGE_INNER ? " | %" PRId64 : " %" PRId64, key.value);
    }
    if (page_count(page) > SHOWN_KEYS)
        printf(" ... %u keys", page_count(page));
    else if (page_type(page) == PAGE_INNER)
        printf(" |");
    if (page_type(page) == PAGE_LEAF && page_link(page) != 0)
        printf(" -> %u", page_link(page));
    printf("\n");
}

bool draw_tree(table_t *table, db_error_t *error) {
    if (table->indexed_column == NO_INDEX)
        return fail(error, "the table %s has no index", table->name);
    tree_drawing_t drawing = {-1, 0};
    printf("index of %s on %s: %" PRIu64 " keys, root in page %u\n", table->name,
           table->columns[table->indexed_column].name, table->index.items, tree_root(&table->index));
    if (!tree_level_order(&table->index, draw_node, &drawing, error))
        return false;
    end_level(&drawing);
    return true;
}
