// Files that something else changed. A store with a wrong byte anywhere either gives an error that names the
// file, or still gives every right answer. It never gives a wrong one.
#include "bytes.h"
#include "folder.h"
#include "model.h"
#include "page.h"

static db_error_t error;
static state_t state;
static const disk_t fast = {.without_sync = true};

enum { MOST_FILES = 16 };
static struct {
    char name[LONGEST_FILE_NAME + 1];
    uint8_t *bytes;
    size_t size;
} files[MOST_FILES];
static int file_count;

static void write_file(int file, const uint8_t *bytes, size_t size) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s", folder, files[file].name);
    FILE *out = fopen(path, "wb");
    if (out == NULL || fwrite(bytes, 1, size, out) != size || fclose(out) != 0) {
        perror(path);
        exit(1);
    }
}

static bool read_file(const char *name, void *context, db_error_t *no_error) {
    char path[1024];
    (void)context;
    (void)no_error;
    CHECK(file_count < MOST_FILES);
    snprintf(files[file_count].name, sizeof files[0].name, "%s", name);
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *in = fopen(path, "rb");
    files[file_count].bytes = malloc(1 << 18);
    files[file_count].size = fread(files[file_count].bytes, 1, 1 << 18, in);
    fclose(in);
    file_count++;
    return true;
}

// A store with a few files in two levels, long values, tombstones, and changes that are only in the log.
static void make_files(void) {
    const settings_t settings = {128, 1500, POLICY_TIERING, 3, 10};
    random_state = 21;
    make_keys(20);
    store_t *store = store_open(folder, &settings, &fast, &error);
    int step = 0;
    while (store != NULL && (step < 60 || store->run_count < 3 || memtable_count(store->memtable) < 5)) {
        entry_t change = random_change(&state, 250);
        CHECK_GOOD(store_write(store, &change, 1, &error));
        free((void *)change.value.bytes);
        step++;
    }
    CHECK(store != NULL && same_state(store, &state, &error));
    if (store != NULL)
        CHECK_GOOD(store_close(store, &error));
    disk_t disk = {.folder = folder};
    CHECK_GOOD(disk_list(&disk, read_file, NULL, &error));
    CHECK(file_count >= 5);
}

typedef enum { NOTICED, HARMLESS, WRONG } outcome_t;

// Opens the folder and asks for everything. Each answer has to be an error or the right one.
static outcome_t look(void) {
    store_t *store = store_open(folder, NULL, &fast, &error);
    if (store == NULL)
        return strstr(error.text, " is damaged: ") != NULL ? NOTICED : WRONG;
    outcome_t outcome = HARMLESS;
    for (int i = 0; i < KEYS && outcome != WRONG; i++) {
        error.text[0] = '\0';
        if (!same_lookup(store, &state, i, &error))
            outcome = strstr(error.text, " is damaged: ") != NULL ? NOTICED : WRONG;
    }
    error.text[0] = '\0';
    if (outcome != WRONG && !same_range(store, &state, 0, KEYS, &error))
        outcome = strstr(error.text, " is damaged: ") != NULL ? NOTICED : WRONG;
    if (outcome == HARMLESS && !store_check(store, &error))
        outcome = NOTICED;
    store_close(store, &error);
    return outcome;
}

static void put_all_back(void) {
    empty_folder();
    for (int i = 0; i < file_count; i++)
        write_file(i, files[i].bytes, files[i].size);
}

static void test_each_byte(void) {
    int bytes = 0, harmless = 0;
    for (int file = 0; file < file_count; file++)
        for (size_t i = 0; i < files[file].size; i++) {
            put_all_back();
            uint8_t before = files[file].bytes[i];
            files[file].bytes[i] ^= (uint8_t)(1 + random_below(255));
            write_file(file, files[file].bytes, files[file].size);
            files[file].bytes[i] = before;
            outcome_t outcome = look();
            if (outcome == WRONG)
                printf("        %s, byte %zu: %s\n", files[file].name, i, error.text);
            CHECK(outcome != WRONG);
            // The last record of the log, which has no changes, is the only thing that can go without a word.
            CHECK(outcome == NOTICED || strstr(files[file].name, ".log") != NULL);
            harmless += outcome == HARMLESS;
            bytes++;
        }
    CHECK(harmless == 12);
    char sentence[200];
    snprintf(
        sentence, sizeof sentence,
        "each of the %d bytes of a store changed, one at a time: always an error, and never a wrong answer",
        bytes);
    pass(sentence);
}

// The log is tested at each of its lengths in files_test.c: there, less is an older state.
static void test_cut_files(void) {
    for (int file = 0; file < file_count; file++)
        for (size_t size = 0; size < files[file].size && strstr(files[file].name, ".log") == NULL;
             size += 7) {
            put_all_back();
            write_file(file, files[file].bytes, size);
            CHECK(look() == NOTICED);
        }
    for (int file = 0; file < file_count; file++) {
        char path[1024];
        put_all_back();
        snprintf(path, sizeof path, "%s/%s", folder, files[file].name);
        CHECK(unlink(path) == 0 && store_open(folder, NULL, &fast, &error) == NULL);
    }
    pass("a file that was cut or removed is noticed");
}

static void test_exchanged_files(void) {
    for (int a = 0; a < file_count; a++)
        for (int b = 0; b < file_count; b++)
            if (a != b && strstr(files[a].name, ".run") != NULL && strstr(files[b].name, ".run") != NULL) {
                put_all_back();
                write_file(a, files[b].bytes, files[b].size);
                CHECK(look() == NOTICED);
            }
    pass("a sorted file with the name of another one is noticed");
}

// Wrong content whose checksum was written again: nothing can be promised about the answers, but the program
// does not use an offset or a length without looking at it.
static void test_wrong_content(void) {
    for (int round = 0; round < 6000; round++) {
        put_all_back();
        int file = random_below(file_count);
        if (strstr(files[file].name, ".run") == NULL)
            continue;
        uint8_t *bytes = malloc(files[file].size);
        memcpy(bytes, files[file].bytes, files[file].size);
        uint32_t number = (uint32_t)random_below((int)files[file].size / 128);
        uint8_t *page = bytes + number * 128;
        for (int changes = 1 + random_below(3); changes > 0; changes--)
            page[8 + random_below(random_below(2) == 0 ? 24 : 120)] =
                (uint8_t)(random_below(2) == 0 ? random_below(256) : random_below(2) * 255);
        page_seal(page, 128, number);
        write_file(file, bytes, files[file].size);
        free(bytes);
        store_t *store = store_open(folder, NULL, &fast, &error);
        if (store == NULL)
            continue;
        for (int i = 0; i < KEYS; i += 1 + random_below(5))
            same_lookup(store, &state, i, &error);
        same_range(store, &state, random_below(KEYS), KEYS, &error);
        store_check(store, &error);
        store_compact(store, &error);
        store_close(store, &error);
    }
    pass("6000 pages with wrong content and a right checksum do not crash the program");
}

int main(void) {
    make_folder();
    make_files();
    test_each_byte();
    test_cut_files();
    test_exchanged_files();
    test_wrong_content();
    for (int i = 0; i < file_count; i++)
        free(files[i].bytes);
    remove_folder();
    return failures == 0 ? 0 : 1;
}
