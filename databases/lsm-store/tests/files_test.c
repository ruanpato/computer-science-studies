// The two kinds of file, each one by itself: the sorted files and the log.
#include "folder.h"
#include "log.h"
#include "model.h"
#include "page.h"
#include "run.h"

static db_error_t error;
static disk_t disk;

enum { MOST_ENTRIES = 4000 };
static entry_t entries[MOST_ENTRIES];

static void free_entries(int count) {
    for (int i = 0; i < count; i++) {
        free((void *)entries[i].key.bytes);
        free((void *)entries[i].value.bytes);
    }
}

// Entries whose keys are the even numbers, with zeros before them to make them longer.
static void make_entries(int count, uint32_t page_size, uint32_t longest_value) {
    for (int i = 0; i < count; i++) {
        char key[64];
        int width = 6 + (page_size >= 256 ? 10 : 0);
        snprintf(key, sizeof key, "%0*d", width, 2 * i);
        cell_t cell = {(uint32_t)i + 1, (uint32_t)random_below((int)longest_value + 1)};
        if (random_below(10) > 0)
            cell.length %= 40;
        entries[i] = (entry_t){{(uint8_t *)strdup(key), (uint32_t)strlen(key)}, {0}, i % 11 == 3};
        if (!entries[i].deleted)
            entries[i].value = (slice_t){value_bytes(cell), cell.length};
    }
}

static run_t *write_run(int count, uint32_t page_size, uint32_t bits_per_key) {
    run_writer_t writer;
    empty_folder();
    CHECK_GOOD(writer_start(&writer, &disk, 1, page_size, bits_per_key, &error));
    for (int i = 0; i < count; i++)
        CHECK_GOOD(writer_add(&writer, &entries[i], &error));
    CHECK_GOOD(writer_finish(&writer, &error));
    uint32_t pages = writer.page_number;
    writer_close(&writer);
    run_t *run = run_open(&disk, 1, page_size, pages, &error);
    CHECK(run != NULL);
    return run;
}

static bool same_entry(const entry_t *a, const entry_t *b) {
    return a->deleted == b->deleted && compare_keys(a->key, b->key) == 0 &&
           compare_keys(a->value, b->value) == 0;
}

// The pages that an entry takes when it does not fit in one, and 1 when it does.
static uint64_t pages_of(const entry_t *entry, uint32_t page_size) {
    return (entry_size(entry) + page_size - PAGE_HEADER - 1) / (page_size - PAGE_HEADER);
}

// Goes through the file from a key on, whose first entry has to be the one of this position.
static void check_cursor(const run_t *run, slice_t from, int at, int count) {
    run_cursor_t cursor;
    uint64_t pages = 0;
    CHECK_GOOD(cursor_start(&cursor, run, from, &pages, &error));
    // One page may end before the key, and a long entry there is not read to its end.
    CHECK(pages <= 1 + (at < count ? pages_of(&entries[at], run->page_size) : 0));
    for (; !cursor.at_end && at < count; at++) {
        CHECK(same_entry(&cursor.entry, &entries[at]));
        CHECK_GOOD(cursor_next(&cursor, &error));
    }
    CHECK(cursor.at_end && at == count && pages <= run->entry_pages);
    cursor_close(&cursor);
}

static void check_run(const run_t *run, int count) {
    buffer_t buffer = {0};
    for (int i = 0; i < count; i++) {
        entry_t entry;
        bool found;
        uint64_t pages = 0;
        CHECK(run_guess(run, entries[i].key) == KEY_POSSIBLE);
        CHECK_GOOD(run_get(run, entries[i].key, &buffer, &entry, &found, &pages, &error));
        CHECK(found && same_entry(&entry, &entries[i]) && pages == pages_of(&entries[i], run->page_size));
    }
    buffer_free(&buffer);
    for (int i = 0; i <= count; i += 1 + count / 40) {
        char after[65] = "";
        check_cursor(run, i < count ? entries[i].key : slice_of("a"), i, count);
        if (i > 0) // the key that would come right after the one before this
            snprintf(after, sizeof after, "%.*s!", (int)entries[i - 1].key.length, entries[i - 1].key.bytes);
        check_cursor(run, slice_of(after), i, count);
    }
    CHECK_GOOD(run_check(run, &error));
}

static void test_runs(void) {
    static const uint32_t sizes[] = {128, 256, 4096, 32768};
    for (int i = 0; i < 4; i++)
        for (int count = 1; count <= 900; count = count * 3 + 2) {
            make_entries(count, sizes[i], 3 * sizes[i]);
            run_t *run = write_run(count, sizes[i], (uint32_t)random_below(13));
            if (run != NULL)
                check_run(run, count);
            run_close(run);
            free_entries(count);
        }
    pass("a sorted file gives back its entries, by key and in order, and reads one page for each key or the "
         "pages of its value");
}

static void test_missing_keys(void) {
    make_entries(MOST_ENTRIES, 4096, 60);
    run_t *run = write_run(MOST_ENTRIES, 4096, 10);
    buffer_t buffer = {0};
    int outside = 0, refused = 0, mistakes = 0;
    for (int i = -1; run != NULL && i < MOST_ENTRIES; i++) {
        char key[32];
        snprintf(key, sizeof key, "%016d", 2 * i + 1); // the odd numbers are not there
        if (i < 0)
            strcpy(key, "!");
        guess_t guess = run_guess(run, slice_of(key));
        outside += guess == KEY_OUTSIDE;
        refused += guess == KEY_REFUSED;
        mistakes += guess == KEY_POSSIBLE;
        entry_t entry;
        bool found;
        uint64_t pages = 0;
        CHECK_GOOD(run_get(run, slice_of(key), &buffer, &entry, &found, &pages, &error));
        CHECK(!found && pages == 1);
    }
    CHECK(outside == 2 && refused + mistakes == MOST_ENTRIES - 1);
    CHECK(mistakes > 0 && mistakes < MOST_ENTRIES / 50); // 0.8% are expected
    buffer_free(&buffer);
    run_close(run);
    free_entries(MOST_ENTRIES);
    pass("the filter refuses almost every key that the file does not have, without reading a page");
}

static void test_writer_order(void) {
    run_writer_t writer;
    empty_folder();
    entry_t b = {slice_of("b"), slice_of("1"), false}, a = {slice_of("a"), slice_of("2"), false};
    CHECK_GOOD(writer_start(&writer, &disk, 1, 128, 10, &error));
    CHECK_GOOD(writer_add(&writer, &b, &error));
    CHECK(!writer_add(&writer, &a, &error) && !writer_add(&writer, &b, &error));
    writer_close(&writer);
    pass("a sorted file refuses a key that does not come after the last one");
}

// The log

typedef struct {
    uint32_t seen;
    bool same;
} replay_t;

static bool compare_change(const entry_t *change, void *context, db_error_t *no_error) {
    replay_t *replay = context;
    (void)no_error;
    replay->same = replay->same && replay->seen < MOST_ENTRIES && same_entry(change, &entries[replay->seen]);
    replay->seen++;
    return true;
}

static uint8_t *read_file(const char *name, size_t *size) {
    char path[1024];
    uint8_t *bytes = malloc(1 << 20);
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *file = fopen(path, "rb");
    *size = file == NULL ? 0 : fread(bytes, 1, 1 << 20, file);
    if (file != NULL)
        fclose(file);
    return bytes;
}

static void write_file(const char *name, const uint8_t *bytes, size_t size) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *file = fopen(path, "wb");
    if (file == NULL || fwrite(bytes, 1, size, file) != size || fclose(file) != 0) {
        perror(path);
        exit(1);
    }
}

// Opens the log again and says how many changes it has, or -1 when it is refused.
static int replayed(uint64_t *dropped) {
    write_log_t log;
    replay_t replay = {0, true};
    if (!log_open(&log, &disk, 7, compare_change, &replay, dropped, &error))
        return -1;
    CHECK(replay.same);
    log_close(&log);
    return (int)replay.seen;
}

enum { RECORDS = 6 };
static size_t ends[RECORDS + 1]; // the size of the file after each record
static int changes_at[RECORDS + 1];

// Six records of 1, 2, 3, 1, 2 and 3 changes.
static void write_records(bool finish) {
    write_log_t log;
    empty_folder();
    CHECK_GOOD(log_create(&log, &disk, 7, &error));
    ends[0] = LOG_HEADER;
    changes_at[0] = 0;
    for (int i = 0; i < RECORDS; i++) {
        uint32_t count = (uint32_t)(1 + i % 3);
        CHECK_GOOD(log_write(&log, entries + changes_at[i], count, &error));
        ends[i + 1] = (size_t)log.file.size;
        changes_at[i + 1] = changes_at[i] + (int)count;
    }
    if (finish)
        CHECK_GOOD(log_finish(&log, &error) && log_finish(&log, &error)); // the second one has nothing to do
    log_close(&log);
}

static void test_cut_log(void) {
    size_t size;
    uint64_t dropped;
    make_entries(MOST_ENTRIES, 256, 100);
    write_records(false);
    uint8_t *bytes = read_file("000007.log", &size);
    CHECK(size == ends[RECORDS] && replayed(&dropped) == changes_at[RECORDS] && dropped == 0);
    for (size_t length = 0; length <= size; length++) {
        write_file("000007.log", bytes, length);
        if (length < LOG_HEADER) {
            CHECK(replayed(&dropped) == -1);
            continue;
        }
        int whole = 0;
        while (whole < RECORDS && ends[whole + 1] <= length)
            whole++;
        CHECK(replayed(&dropped) == changes_at[whole] && dropped == length - ends[whole]);
        CHECK(replayed(&dropped) == changes_at[whole] && dropped == 0); // the end was cut the first time
    }
    free(bytes);
    pass("a log cut at any byte has the records before it, all of their changes and nothing else");
}

// Garbage in the place of the last record, which a crash may leave, and then another record after the cut.
static void test_garbage_at_the_end(void) {
    size_t size;
    uint64_t dropped;
    write_records(false);
    uint8_t *bytes = read_file("000007.log", &size);
    for (int round = 0; round < 300; round++) {
        int kind = round % 3;
        for (size_t i = ends[RECORDS - 1]; i < size; i++)
            bytes[i] = kind == 0 ? 0 : kind == 1 ? (uint8_t)random_below(256) : (uint8_t)random_below(3);
        write_file("000007.log", bytes, size);
        CHECK(replayed(&dropped) == changes_at[RECORDS - 1] && dropped == size - ends[RECORDS - 1]);
        write_log_t log;
        replay_t replay = {0, true};
        CHECK_GOOD(log_open(&log, &disk, 7, compare_change, &replay, &dropped, &error));
        CHECK_GOOD(log_write(&log, entries + changes_at[RECORDS - 1], 2, &error));
        log_close(&log);
        CHECK(replayed(&dropped) == changes_at[RECORDS - 1] + 2 && dropped == 0);
    }
    free(bytes);
    pass("a last record of zeros or of garbage is dropped, and the next one takes its place");
}

static void test_damaged_log(void) {
    size_t size;
    uint64_t dropped;
    write_records(true);
    uint8_t *bytes = read_file("000007.log", &size);
    CHECK(size == ends[RECORDS] + LOG_RECORD);
    for (size_t i = 0; i < size; i++) {
        uint8_t before = bytes[i];
        bytes[i] ^= (uint8_t)(1 << random_below(8));
        write_file("000007.log", bytes, size);
        // Only the record that closes the log can be lost, and it has no changes.
        CHECK(replayed(&dropped) == (i < ends[RECORDS] ? -1 : changes_at[RECORDS]));
        CHECK(i >= ends[RECORDS] || strstr(error.text, "000007.log is damaged: byte ") != NULL);
        bytes[i] = before;
    }
    free(bytes);
    pass("in a log that was closed, a change in any byte is noticed and the error says where");
}

// A value with a whole log in it, cut in the middle: what is after the cut is not a record of this log.
static void test_log_in_a_value(void) {
    size_t size;
    uint64_t dropped;
    write_log_t log;
    write_records(false);
    uint8_t *bytes = read_file("000007.log", &size);
    entry_t change = {slice_of("log"), {bytes, (uint32_t)size}, false};
    empty_folder();
    CHECK_GOOD(log_create(&log, &disk, 7, &error) && log_write(&log, &change, 1, &error));
    size_t whole = (size_t)log.file.size;
    log_close(&log);
    uint8_t *outer = read_file("000007.log", &size);
    CHECK(size == whole);
    write_file("000007.log", outer, size - 1);
    CHECK(replayed(&dropped) == 0 && dropped == size - 1 - LOG_HEADER);
    free(bytes);
    free(outer);
    free_entries(MOST_ENTRIES);
    pass("a value that looks like a log is not taken for one");
}

int main(void) {
    make_folder();
    disk = (disk_t){.without_sync = true};
    if (!disk_open(&disk, folder, &error)) {
        printf("FAILED  %s\n", error.text);
        return 1;
    }
    test_runs();
    test_missing_keys();
    test_writer_order();
    test_cut_log();
    test_garbage_at_the_end();
    test_damaged_log();
    test_log_in_a_value();
    disk_close(&disk);
    remove_folder();
    return failures == 0 ? 0 : 1;
}
