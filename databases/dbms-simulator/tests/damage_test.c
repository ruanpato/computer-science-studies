// Tests with files that are cut or changed. A cut file and a changed byte are always noticed. A changed page
// whose checksum was written again may look right, and then the program may find wrong rows, but it ends by
// itself and stays inside its memory, which AddressSanitizer watches.
#include "../src/table.h"
#include "folder.h"
#include <fcntl.h>

static db_error_t error;
static const char *const extensions[] = {".table", ".values", ".index"};
static const column_t columns[] = {{TYPE_INTEGER, "id"}, {TYPE_TEXT, "story"}, {TYPE_INTEGER, "shelf"}};
enum { PAGE = 128, MOST_BYTES = 40000 };

typedef struct {
    uint8_t bytes[MOST_BYTES];
    size_t size;
} copy_t;

static copy_t copies[3];

static void make_path(char *path, size_t size, int file) {
    snprintf(path, size, "%s/lost_items%s", folder, extensions[file]);
}

static void read_copy(int file) {
    char path[1024];
    make_path(path, sizeof path, file);
    FILE *stream = fopen(path, "rb");
    copies[file].size = stream == NULL ? 0 : fread(copies[file].bytes, 1, MOST_BYTES, stream);
    CHECK(copies[file].size > 0 && copies[file].size < MOST_BYTES);
    if (stream != NULL)
        fclose(stream);
}

static void write_copy(int file, size_t size) {
    char path[1024];
    make_path(path, sizeof path, file);
    int descriptor = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    CHECK(descriptor >= 0 && write(descriptor, copies[file].bytes, size) == (ssize_t)size);
    close(descriptor);
}

// A table with rows, long values, free pages of each kind and an index with three levels.
static void make_files(void) {
    database_t database;
    cost_t cost;
    char story[400];
    memset(story, 'z', sizeof story);
    CHECK_GOOD(database_open(&database, folder, PAGE, 16, &error));
    CHECK_GOOD(table_create(&database, "lost_items", columns, 3, &error));
    table_t *table = database_table(&database, "lost_items", &error);
    CHECK_GOOD(table_create_index(&database, table, 0, &cost, &error));
    for (int i = 0; i < 70; i++) {
        value_t row[] = {{.type = TYPE_INTEGER, .integer = i * 37 % 70},
                         {.type = TYPE_TEXT, .text = story, .length = i % 10 == 0 ? (uint32_t)(i * 5) : 5},
                         {.type = TYPE_INTEGER, .integer = i % 7}};
        CHECK_GOOD(table_insert(&database, table, row, 1, &cost, &error));
    }
    condition_t some = {0, LESS, {.type = TYPE_INTEGER, .integer = 25}};
    CHECK_GOOD(table_delete(&database, table, &some, 1, PATH_INDEX_IF_USEFUL, &cost, &error));
    CHECK_GOOD(table_check(&database, table, &cost, &error));
    CHECK(table->rows.first_free != 0 && table->values.first_free != 0 && table->index.first_free != 0);
    database_close(&database);
    for (int file = 0; file < 3; file++)
        read_copy(file);
}

// Opens the database and checks the table. Returns whether something was wrong.
static bool problem_noticed(void) {
    database_t database;
    cost_t cost;
    error.text[0] = '\0';
    CHECK_GOOD(database_open(&database, folder, PAGE, 16, &error));
    table_t *table = database_table(&database, "lost_items", &error);
    bool right = table != NULL && table_check(&database, table, &cost, &error);
    database_close(&database);
    CHECK(right == (error.text[0] == '\0'));
    return !right;
}

static void test_cut_files(void) {
    for (int file = 0; file < 3; file++) {
        for (size_t size = 0; size < copies[file].size; size += size % PAGE == 0 ? 1 : PAGE / 2 - 1) {
            write_copy(file, size);
            CHECK(problem_noticed());
        }
        char path[1024];
        make_path(path, sizeof path, file);
        unlink(path);
        CHECK(problem_noticed());
        write_copy(file, copies[file].size);
        CHECK(!problem_noticed());
    }
    pass("a file that was cut, at any page, or that is missing is noticed, with a sentence that says which");
}

static void test_changed_bytes(void) {
    for (int file = 0; file < 3; file++)
        for (size_t i = 0; i < copies[file].size; i++) {
            uint8_t change = (uint8_t)(1 + random_below(255));
            copies[file].bytes[i] ^= change;
            write_copy(file, copies[file].size);
            CHECK(problem_noticed());
            copies[file].bytes[i] ^= change;
            if (i + 1 == copies[file].size)
                write_copy(file, copies[file].size);
        }
    pass("one changed byte, anywhere in the three files, is noticed");
}

// A record of the three columns: an INTEGER, a TEXT and an INTEGER.
static bool is_row(const uint8_t *record, uint32_t length) {
    static uint8_t page[PAGE];
    table_t table = {.column_count = 3};
    value_t row[MOST_COLUMNS];
    uint32_t first_pages[MOST_COLUMNS];
    memcpy(table.columns, columns, sizeof columns);
    rows_start(page, PAGE, 1);
    CHECK(rows_insert(page, PAGE, record, length) == 0);
    return table_decode(&table, page, 0, row, first_pages);
}

static void test_records(void) {
    // The id 1; a text in the row with 2 bytes, or a long one with 300 bytes from page 4; and the shelf 9.
    const uint8_t right[] = {1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 'h', 'i', 9, 0, 0, 0, 0, 0, 0, 0};
    const uint8_t right_long[] = {1, 0, 0, 0, 0, 0, 0, 0, 1, 44, 1, 0, 0, 4, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0};
    uint8_t wrong[sizeof right_long + 1] = {0};
    CHECK(is_row(right, sizeof right) && is_row(right_long, sizeof right_long));
    for (uint32_t length = 1; length < sizeof right; length++)
        CHECK(!is_row(right, length));
    for (uint32_t length = 1; length < sizeof right_long; length++)
        CHECK(!is_row(right_long, length));
    memcpy(wrong, right, sizeof right);
    CHECK(!is_row(wrong, sizeof right + 1)); // a byte too many
    wrong[8] = 2;                            // neither in the row nor out of it
    CHECK(!is_row(wrong, sizeof right));
    wrong[8] = 0, wrong[9] = 200; // longer than the record
    CHECK(!is_row(wrong, sizeof right));
    memcpy(wrong, right_long, sizeof right_long);
    wrong[13] = 0; // a long text without a first page
    CHECK(!is_row(wrong, sizeof right_long));
    memcpy(wrong, right_long, sizeof right_long);
    wrong[9] = wrong[10] = 0; // a long text without bytes
    CHECK(!is_row(wrong, sizeof right_long));
    pass("a record that is cut, too long or of another shape is not taken for a row");
}

static bool ignore_row(const value_t *row, void *context, db_error_t *no_error) {
    (void)context;
    (void)no_error;
    uint32_t *sum = context;
    for (uint32_t i = 0; i < row[1].length; i++)
        *sum += (uint8_t)row[1].text[i];
    return true;
}

// Uses a table whose pages may say anything: each call may work or fail.
static void use_table(void) {
    database_t database;
    cost_t cost;
    char story[200];
    uint32_t sum = 0;
    const bool wanted[] = {true, true, true};
    memset(story, 'y', sizeof story);
    CHECK_GOOD(database_open(&database, folder, PAGE, 4, &error));
    table_t *table = database_table(&database, "lost_items", &error);
    if (table != NULL) {
        // The columns may be other ones too, and the statements need these three.
        bool same = table->column_count == 3;
        for (int i = 0; i < 3 && same; i++)
            same = table->columns[i].type == columns[i].type;
        condition_t range[] = {{0, GREATER, {.type = TYPE_INTEGER, .integer = 30}},
                               {0, LESS, {.type = TYPE_INTEGER, .integer = 60}}};
        table_check(&database, table, &cost, &error);
        if (same) {
            table_select(&database, table, range, 2, wanted, PATH_INDEX_IF_USEFUL, ignore_row, &sum, &cost,
                         &error);
            table_select(&database, table, NULL, 0, wanted, PATH_FULL_SCAN, ignore_row, &sum, &cost, &error);
            for (int i = 0; i < 6; i++) {
                value_t row[] = {{.type = TYPE_INTEGER, .integer = 10 * i},
                                 {.type = TYPE_TEXT, .text = story, .length = i % 2 == 0 ? 200 : 3},
                                 {.type = TYPE_INTEGER, .integer = i}};
                if (!table_insert(&database, table, row, 1, &cost, &error))
                    break;
            }
            table_delete(&database, table, range, 2, PATH_INDEX_IF_USEFUL, &cost, &error);
            table_delete(&database, table, range, 1, PATH_FULL_SCAN, &cost, &error);
        }
    }
    database_close(&database);
}

static void test_forged_pages(int times) {
    for (int i = 0; i < times; i++) {
        int file = random_below(3);
        copy_t right = copies[file];
        for (int change = random_below(3); change >= 0; change--) {
            uint32_t number = (uint32_t)random_below((int)(copies[file].size / PAGE));
            uint8_t *page = copies[file].bytes + number * PAGE;
            // Small numbers, and the first bytes of a page, are where the structure is.
            int at = random_below(3) == 0 ? random_below(PAGE) : 8 + random_below(44);
            page[at] = (uint8_t)(random_below(2) == 0 ? random_below(20) : random_below(256));
            page_seal(page, PAGE, number);
        }
        write_copy(file, copies[file].size);
        use_table();
        copies[file] = right;
        for (int other = 0; other < 3; other++)
            write_copy(other, copies[other].size);
    }
    CHECK(!problem_noticed());
    pass("pages with wrong content and a right checksum end in an error or in wrong rows, never in a crash");
}

int main(void) {
    make_folder();
    test_records();
    make_files();
    test_cut_files();
    test_changed_bytes();
    test_forged_pages(5000);
    remove_folder();
    return failures == 0 ? 0 : 1;
}
