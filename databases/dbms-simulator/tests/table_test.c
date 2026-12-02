// Tests of whole tables. After random statements, the files follow the rules, and a SELECT finds the rows of
// a model in memory, with the index and without it.
#include "../src/table.h"
#include "folder.h"
#include <signal.h>
#include <sys/resource.h>

static db_error_t error;

typedef struct {
    int64_t id, shelf;
    uint32_t length;
    char first; // the story has this letter, the next one, and so on
} item_t;

enum { MOST_ITEMS = 600, LONGEST_STORY = 1200 };
static item_t model[MOST_ITEMS];
static int model_count;

static const column_t columns[] = {{TYPE_INTEGER, "id"}, {TYPE_TEXT, "story"}, {TYPE_INTEGER, "shelf"}};
enum { ID, STORY, SHELF };

static const char *story_of(const item_t *item) {
    static char stories[2][LONGEST_STORY];
    static int turn;
    char *story = stories[turn = 1 - turn];
    for (uint32_t i = 0; i < item->length; i++)
        story[i] = (char)('a' + (item->first + (int)i) % 26);
    return story;
}

// The lengths around a limit are the interesting ones: the end of a short text, and of a page of a long one.
static uint32_t random_length(uint32_t page_size) {
    switch (random_below(4)) {
    case 0:
        return (uint32_t)random_below(12);
    case 1:
        return page_size / 4 - 24 + (uint32_t)random_below(12);
    case 2: {
        uint32_t pages = 1 + (uint32_t)random_below(3), bytes = pages * (page_size - PAGE_HEADER);
        return bytes < LONGEST_STORY - 2 ? bytes - 1 + (uint32_t)random_below(3) : LONGEST_STORY - 1;
    }
    default:
        return (uint32_t)random_below(page_size < LONGEST_STORY ? (int)page_size : LONGEST_STORY);
    }
}

static void insert(database_t *database, table_t *table, int rows, uint32_t page_size) {
    value_t values[3 * 8];
    char *stories[8];
    cost_t cost;
    for (int i = 0; i < rows; i++) {
        item_t item = {random_below(200) - 100, random_below(6), random_length(page_size),
                       (char)random_below(26)};
        model[model_count + i] = item;
        stories[i] = malloc(item.length + 1);
        memcpy(stories[i], story_of(&item), item.length);
        values[3 * i + ID] = (value_t){.type = TYPE_INTEGER, .integer = item.id};
        values[3 * i + STORY] = (value_t){.type = TYPE_TEXT, .text = stories[i], .length = item.length};
        values[3 * i + SHELF] = (value_t){.type = TYPE_INTEGER, .integer = item.shelf};
    }
    CHECK_GOOD(table_insert(database, table, values, rows, &cost, &error));
    CHECK(cost.rows == (uint64_t)rows);
    model_count += rows;
    for (int i = 0; i < rows; i++)
        free(stories[i]);
}

static bool compare_numbers(int64_t a, comparison_t comparison, int64_t b) {
    switch (comparison) {
    case EQUAL:
        return a == b;
    case NOT_EQUAL:
        return a != b;
    case LESS:
        return a < b;
    case LESS_OR_EQUAL:
        return a <= b;
    case GREATER:
        return a > b;
    default:
        return a >= b;
    }
}

static bool item_meets(const item_t *item, const condition_t *conditions, int count) {
    for (int i = 0; i < count; i++) {
        const value_t *value = &conditions[i].value;
        int64_t number = conditions[i].column == ID ? item->id : item->shelf;
        if (conditions[i].column == STORY) {
            uint32_t shorter = item->length < value->length ? item->length : value->length;
            int order = shorter == 0 ? 0 : memcmp(story_of(item), value->text, shorter);
            number = order != 0 ? order : (int64_t)item->length - value->length;
        }
        if (!compare_numbers(number, conditions[i].comparison,
                             conditions[i].column == STORY ? 0 : value->integer))
            return false;
    }
    return true;
}

// From 0 to 3 conditions. A text to compare with comes from the model, so that some are equal.
static int random_conditions(condition_t *conditions, char *text) {
    int count = random_below(4);
    for (int i = 0; i < count; i++) {
        int column = random_below(5);
        column = column == 0 ? SHELF : column == 1 ? STORY : ID;
        conditions[i] = (condition_t){column, (comparison_t)random_below(6), {.type = columns[column].type}};
        value_t *value = &conditions[i].value;
        value->integer = column == ID ? random_below(220) - 110 : random_below(7);
        value->text = "";
        if (random_below(40) == 0)
            value->integer = random_below(2) == 0 ? INT64_MIN : INT64_MAX;
        if (column == STORY && model_count > 0) {
            const item_t *item = &model[random_below(model_count)];
            value->text = memcpy(text + i * LONGEST_STORY, story_of(item), item->length);
            value->length = item->length;
        }
    }
    return count;
}

typedef struct {
    bool seen[MOST_ITEMS];
    int rows;
    int64_t last_id;
    bool in_order;
} selected_t;

// Each row found has to be one of the model that was not found yet.
static bool check_off(const value_t *row, void *context, db_error_t *no_error) {
    (void)no_error;
    selected_t *selected = context;
    int i = 0;
    for (; i < model_count; i++)
        if (!selected->seen[i] && model[i].id == row[ID].integer && model[i].shelf == row[SHELF].integer &&
            model[i].length == row[STORY].length &&
            memcmp(story_of(&model[i]), row[STORY].text, row[STORY].length) == 0)
            break;
    CHECK(i < model_count);
    if (i < model_count)
        selected->seen[i] = true;
    selected->in_order = selected->in_order && (selected->rows == 0 || row[ID].integer >= selected->last_id);
    selected->last_id = row[ID].integer;
    selected->rows++;
    return true;
}

static void compare_select(database_t *database, table_t *table) {
    static char text[3 * LONGEST_STORY];
    const bool wanted[] = {true, true, true};
    condition_t conditions[3];
    int count = random_conditions(conditions, text), expected = 0;
    for (int i = 0; i < model_count; i++)
        expected += item_meets(&model[i], conditions, count);
    for (int path = PATH_INDEX_IF_USEFUL; path <= PATH_FULL_SCAN; path++) {
        selected_t selected = {.in_order = true};
        cost_t cost;
        CHECK_GOOD(table_select(database, table, conditions, count, wanted, (path_t)path, check_off,
                                &selected, &cost, &error));
        CHECK(selected.rows == expected && cost.rows == (uint64_t)expected);
        for (int i = 0; i < model_count; i++)
            CHECK(selected.seen[i] == item_meets(&model[i], conditions, count));
        CHECK(!cost.used_index || selected.in_order);
        CHECK(pages_written(&cost) == 0);
        // Without the index, every page of rows is read once, whatever the cache.
        CHECK(cost.used_index || cost.table.reads == table->rows.page_count - 1);
    }
}

static void delete_some(database_t *database, table_t *table) {
    static char text[3 * LONGEST_STORY];
    condition_t conditions[3];
    cost_t cost;
    int count = random_conditions(conditions, text), kept = 0;
    if (count == 0 && random_below(5) != 0)
        return;
    CHECK_GOOD(table_delete(database, table, conditions, count, (path_t)random_below(2), &cost, &error));
    for (int i = 0; i < model_count; i++)
        if (!item_meets(&model[i], conditions, count))
            model[kept++] = model[i];
    CHECK(cost.rows == (uint64_t)(model_count - kept));
    model_count = kept;
}

static void test_random_statements(uint32_t page_size, int cache, int steps) {
    database_t database;
    cost_t cost;
    empty_folder();
    model_count = 0;
    CHECK_GOOD(database_open(&database, folder, page_size, cache, &error));
    CHECK_GOOD(table_create(&database, "lost_items", columns, 3, &error));
    for (int step = 0; step < steps && failures == 0; step++) {
        table_t *table = database_table(&database, "lost_items", &error);
        if (step == steps / 4)
            CHECK_GOOD(table_create_index(&database, table, ID, &cost, &error));
        if (model_count + 8 < MOST_ITEMS && random_below(5) != 0)
            insert(&database, table, 1 + random_below(8), page_size);
        else
            delete_some(&database, table);
        CHECK_GOOD(table_check(&database, table, &cost, &error));
        CHECK(cost.rows == (uint64_t)model_count);
        compare_select(&database, table);
        if (random_below(20) == 0) {
            database_close(&database);
            CHECK_GOOD(database_open(&database, folder, DEFAULT_PAGE, cache, &error));
        }
    }
    database_close(&database);
}

static bool ignore_row(const value_t *row, void *context, db_error_t *no_error) {
    (void)row;
    (void)context;
    (void)no_error;
    return true;
}

// 1000 rows with one long value each. What is read depends on the query only.
static void test_counts(void) {
    database_t database;
    cost_t cost, again;
    char story[3000];
    memset(story, 'z', sizeof story);
    empty_folder();
    CHECK_GOOD(database_open(&database, folder, 1024, 16, &error));
    CHECK_GOOD(table_create(&database, "lost_items", columns, 3, &error));
    table_t *table = database_table(&database, "lost_items", &error);
    for (int i = 0; i < 1000; i++) {
        value_t row[] = {{.type = TYPE_INTEGER, .integer = i * 7 % 1000},
                         {.type = TYPE_TEXT, .text = story, .length = sizeof story},
                         {.type = TYPE_INTEGER, .integer = i}};
        CHECK_GOOD(table_insert(&database, table, row, 1, &cost, &error));
    }
    CHECK_GOOD(table_create_index(&database, table, ID, &cost, &error));
    condition_t one = {ID, EQUAL, {.type = TYPE_INTEGER, .integer = 500}};
    const bool only_shelf[] = {false, false, true}, with_story[] = {false, true, true};
    uint8_t root[LARGEST_PAGE];
    CHECK_GOOD(file_read(&table->index, tree_root(&table->index), ALLOW(PAGE_INNER), root, &error));

    CHECK_GOOD(table_select(&database, table, &one, 1, only_shelf, PATH_INDEX_IF_USEFUL, ignore_row, NULL,
                            &cost, &error));
    CHECK(cost.used_index && cost.rows == 1 && cost.table.reads == 1 && cost.values.reads == 0);
    CHECK(cost.index.reads == page_level(root) + 1u);
    CHECK_GOOD(table_select(&database, table, &one, 1, only_shelf, PATH_INDEX_IF_USEFUL, ignore_row, NULL,
                            &again, &error));
    CHECK(memcmp(&cost, &again, sizeof cost) == 0);
    // "More than 998" starts at 999, and does not read the page of the row with 998.
    condition_t last_one = {ID, GREATER, {.type = TYPE_INTEGER, .integer = 998}};
    CHECK_GOOD(table_select(&database, table, &last_one, 1, only_shelf, PATH_INDEX_IF_USEFUL, ignore_row,
                            NULL, &cost, &error));
    CHECK(cost.rows == 1 && cost.table.requests == 1);
    pass("a lookup by the index reads a page of each level and the page of the row, and as many the next "
         "time");

    CHECK_GOOD(
        table_select(&database, table, &one, 1, with_story, PATH_FULL_SCAN, ignore_row, NULL, &cost, &error));
    CHECK(cost.table.reads == table->rows.page_count - 1 && cost.index.requests == 0);
    CHECK(cost.values.reads == 3); // 3000 bytes in pages with 1008
    condition_t other_length = {STORY, EQUAL, {.type = TYPE_TEXT, .text = story, .length = sizeof story - 1}};
    CHECK_GOOD(table_select(&database, table, &other_length, 1, with_story, PATH_FULL_SCAN, ignore_row, NULL,
                            &cost, &error));
    CHECK(cost.rows == 0 && cost.values.reads == 0);
    pass("a long value is read only when the row is chosen or a condition needs its bytes");

    uint32_t rows = table->rows.page_count, values = table->values.page_count, keys = table->index.page_count;
    CHECK_GOOD(table_delete(&database, table, NULL, 0, PATH_FULL_SCAN, &cost, &error));
    CHECK(cost.rows == 1000);
    CHECK_GOOD(table_check(&database, table, &cost, &error));
    for (int i = 0; i < 1000; i++) {
        value_t row[] = {{.type = TYPE_INTEGER, .integer = i * 7 % 1000},
                         {.type = TYPE_TEXT, .text = story, .length = sizeof story},
                         {.type = TYPE_INTEGER, .integer = i}};
        CHECK_GOOD(table_insert(&database, table, row, 1, &cost, &error));
    }
    CHECK_GOOD(table_check(&database, table, &cost, &error));
    CHECK(table->rows.page_count <= rows && table->values.page_count <= values);
    CHECK(table->index.page_count <= keys);
    database_close(&database);
    pass("a table that lost all of its rows takes them again without larger files");
}

static void test_wrong_calls(void) {
    database_t database;
    cost_t cost;
    empty_folder();
    CHECK(!database_open(&database, folder, 100, 16, &error) &&
          !database_open(&database, folder, 384, 16, &error));
    CHECK(!database_open(&database, folder, 128, 0, &error) &&
          !database_open(&database, folder, 128, 5000, &error));
    CHECK_GOOD(database_open(&database, folder, 128, 16, &error));
    const column_t twice[] = {{TYPE_INTEGER, "id"}, {TYPE_TEXT, "id"}}, bad_name[] = {{TYPE_TEXT, "../id"}};
    column_t many[MOST_COLUMNS], long_names[4];
    for (int i = 0; i < MOST_COLUMNS; i++) {
        many[i].type = TYPE_TEXT;
        snprintf(many[i].name, sizeof many[i].name, "c%d", i);
    }
    for (int i = 0; i < 4; i++) {
        long_names[i].type = TYPE_INTEGER;
        memset(long_names[i].name, "abcd"[i], LONGEST_NAME);
        long_names[i].name[LONGEST_NAME] = 0;
    }
    CHECK(!table_create(&database, "t", twice, 2, &error) &&
          !table_create(&database, "t", bad_name, 1, &error));
    CHECK(!table_create(&database, "../t", columns, 3, &error) &&
          !table_create(&database, "", columns, 3, &error));
    CHECK(!table_create(&database, "t", many, MOST_COLUMNS, &error));
    CHECK(!table_create(&database, "t", long_names, 4, &error));
    CHECK(database.table_count == 0);
    CHECK_GOOD(table_create(&database, "t", columns, 3, &error));
    CHECK(!table_create(&database, "t", columns, 3, &error));
    table_t *table = database_table(&database, "t", &error);
    const value_t wrong_type[] = {{.type = TYPE_INTEGER}, {.type = TYPE_INTEGER}, {.type = TYPE_INTEGER}};
    CHECK(!table_insert(&database, table, wrong_type, 1, &cost, &error));
    CHECK(!table_create_index(&database, table, STORY, &cost, &error));
    CHECK_GOOD(table_create_index(&database, table, ID, &cost, &error));
    CHECK(!table_create_index(&database, table, SHELF, &cost, &error));
    CHECK_GOOD(table_check(&database, table, &cost, &error));
    CHECK(database_table(&database, "other", &error) == NULL);
    database_close(&database);
    pass("a wrong page size, cache, name, column, type or index is refused, and changes nothing");
}

// The system refuses to write after a number of bytes, as it does when a disk is full.
static void test_full_disk(void) {
    struct rlimit before, limit;
    database_t database;
    cost_t cost;
    char story[900];
    memset(story, 'z', sizeof story);
    empty_folder();
    CHECK_GOOD(database_open(&database, folder, 256, 4, &error));
    CHECK_GOOD(table_create(&database, "lost_items", columns, 3, &error));
    table_t *table = database_table(&database, "lost_items", &error);
    signal(SIGXFSZ, SIG_IGN);
    getrlimit(RLIMIT_FSIZE, &before);
    limit = before;
    limit.rlim_cur = 10000;
    setrlimit(RLIMIT_FSIZE, &limit);
    bool good = true;
    int inserted = 0;
    for (; good && inserted < 100; inserted++) {
        value_t row[] = {{.type = TYPE_INTEGER, .integer = inserted},
                         {.type = TYPE_TEXT, .text = story, .length = sizeof story},
                         {.type = TYPE_INTEGER, .integer = 1}};
        good = table_insert(&database, table, row, 1, &cost, &error);
    }
    CHECK(!good && inserted > 5 && strstr(error.text, "cannot write to ") != NULL);
    CHECK(database_table(&database, "lost_items", &error) == NULL);
    setrlimit(RLIMIT_FSIZE, &before);
    database_close(&database);
    CHECK_GOOD(database_open(&database, folder, 256, 4, &error));
    table = database_table(&database, "lost_items", &error);
    CHECK(table != NULL && table->rows.items == (uint64_t)inserted - 1);
    database_close(&database);
    pass("a disk that fills up is an error that names the file, and the table waits to be opened again");
}

int main(void) {
    make_folder();
    test_random_statements(128, 1, 150);
    test_random_statements(128, 16, 400);
    test_random_statements(256, 3, 400);
    test_random_statements(512, 16, 400);
    test_random_statements(4096, 16, 300);
    pass("after each of 1650 random statements the files are right, and both ways to select find the model's "
         "rows");
    test_counts();
    test_wrong_calls();
    test_full_disk();
    remove_folder();
    return failures == 0 ? 0 : 1;
}
