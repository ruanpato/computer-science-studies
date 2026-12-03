// The whole store against a model in memory, across flushes, merges and reopenings, and the rules that the
// costs and the tombstones follow.
#include "folder.h"
#include "model.h"
#include <sys/wait.h>

static db_error_t error;
static const disk_t fast = {.without_sync = true};

static store_t *open_store(const settings_t *settings) {
    store_t *store = store_open(folder, settings, &fast, &error);
    if (store == NULL) {
        printf("FAILED  %s\n", error.text);
        exit(1);
    }
    return store;
}

static void close_store(store_t *store) {
    CHECK_GOOD(store_close(store, &error));
}

static void free_changes(entry_t *changes, uint32_t count) {
    for (uint32_t i = 0; i < count; i++)
        free((void *)changes[i].value.bytes);
}

// Random work with a store. Returns false as soon as the store and the model disagree.
static bool random_work(const settings_t *settings, int steps, bool early, store_costs_t *total) {
    state_t state = {0};
    uint32_t longest_value = 3 * settings->page_size;
    if (longest_value > 900)
        longest_value = 900;
    empty_folder();
    store_t *store = open_store(settings);
    CHECK(store->created);
    bool same = true;
    for (int step = 0; step < steps && same; step++) {
        entry_t changes[8];
        uint32_t count = random_below(5) == 0 ? (uint32_t)random_below(9) : 1;
        store->drop_tombstones_early = early;
        for (uint32_t i = 0; i < count; i++)
            changes[i] = random_change(&state, longest_value);
        CHECK_GOOD(store_write(store, changes, count, &error));
        CHECK(store_is_settled(store));
        free_changes(changes, count);
        int choice = random_below(400);
        if (choice == 0)
            CHECK_GOOD(store_compact(store, &error));
        else if (choice < 4)
            CHECK_GOOD(store_flush(store, &error));
        else if (choice < 8) {
            total->flushes += store->costs.flushes;
            total->compactions += store->costs.compactions;
            total->moves += store->costs.moves;
            total->tombstones_dropped += store->costs.tombstones_dropped;
            if (random_below(2) == 0)
                close_store(store);
            else
                store_close(store, &error);
            store = open_store(NULL);
            CHECK(!store->created && memcmp(&store->settings, settings, sizeof *settings) == 0);
        }
        same = same_lookup(store, &state, random_below(KEYS), &error);
        int first = random_below(KEYS), last = first + random_below(KEYS - first + 1);
        if (step % 20 == 0)
            same =
                same && same_range(store, &state, first, last, &error) && same_state(store, &state, &error);
        if (step % 100 == 0)
            CHECK_GOOD(store_check(store, &error));
    }
    total->flushes += store->costs.flushes;
    total->compactions += store->costs.compactions;
    total->moves += store->costs.moves;
    total->tombstones_dropped += store->costs.tombstones_dropped;
    same = same && same_state(store, &state, &error);
    close_store(store);
    return same;
}

static void test_random_work(void) {
    store_costs_t total = {0};
    int stores = 0;
    for (int seed = 1; seed <= 6; seed++)
        for (int policy = 0; policy < 2; policy++)
            for (uint32_t fan_out = 2; fan_out <= 8; fan_out += 2 + (uint32_t)(seed % 3)) {
                random_state = 1000003u * (uint64_t)seed + 17u * (uint64_t)policy + fan_out;
                settings_t settings = {128u << random_below(6), 200u << random_below(5), (policy_t)policy,
                                       fan_out, (uint32_t)random_below(4) * 5};
                make_keys(settings.page_size / 4 < 30 ? settings.page_size / 4 : 30);
                CHECK(random_work(&settings, 1200, false, &total));
                stores++;
            }
    CHECK(total.flushes > 1000 && total.compactions > 300 && total.moves > 10 &&
          total.tombstones_dropped > 1000);
    char sentence[200];
    snprintf(sentence, sizeof sentence,
             "%d stores with random settings answer as a map in memory does, after 1200 changes each, with "
             "flushes, merges and reopenings among them",
             stores);
    pass(sentence);
}

static bool put(store_t *store, const char *key, const char *value) {
    return store_put(store, slice_of(key), slice_of(value), &error);
}

// What the store says about a key: its value, "nothing" or "an error". Valid until the next call.
static const char *get(store_t *store, const char *key) {
    static char text[200];
    buffer_t buffer = {0};
    slice_t value;
    bool found;
    if (!store_get(store, slice_of(key), &buffer, &value, &found, NULL, NULL, &error))
        return "an error";
    snprintf(text, sizeof text, "%.*s", found ? (int)value.length : 7,
             found ? (const char *)value.bytes : "nothing");
    buffer_free(&buffer);
    return text;
}

// A boto in the file of level 2 and its tombstone in a newer file. With fan-out 2 and tiering, two files of a
// level become one of the next.
static store_t *boto_and_tombstone(bool early) {
    const settings_t settings = {128, 1 << 20, POLICY_TIERING, 2, 10};
    empty_folder();
    store_t *store = open_store(&settings);
    store->drop_tombstones_early = early;
    CHECK(put(store, "boto", "in the river") && store_flush(store, &error));
    CHECK(put(store, "capybara", "in the pool") && store_flush(store, &error));
    CHECK(store->run_count == 1 && store->runs[0]->level == 2);
    CHECK(store_delete(store, slice_of("boto"), &error) && put(store, "tapir", "asleep"));
    CHECK(strcmp(get(store, "boto"), "nothing") == 0);
    CHECK_GOOD(store_flush(store, &error));
    return store;
}

static void test_tombstones(void) {
    store_t *store = boto_and_tombstone(false);
    CHECK(store->run_count == 2 && store->runs[0]->tombstones == 1 &&
          strcmp(get(store, "boto"), "nothing") == 0);
    // This merge goes down to the file of the boto, and both disappear.
    CHECK_GOOD(store_compact(store, &error));
    CHECK(store->run_count == 1 && store->runs[0]->tombstones == 0 && store->runs[0]->entries == 2);
    CHECK(strcmp(get(store, "boto"), "nothing") == 0);
    close_store(store);
    store = boto_and_tombstone(true);
    CHECK(strcmp(get(store, "boto"), "in the river") == 0); // the deleted boto is back
    close_store(store);
    pass("a tombstone stays while an older file may have the key, and without that rule the key comes back");

    const settings_t settings = {256, 600, POLICY_TIERING, 3, 10};
    store_costs_t total = {0};
    random_state = 4;
    make_keys(20);
    CHECK(!random_work(&settings, 1200, true, &total));
    pass("the random work notices a store that drops its tombstones too early");
}

static void test_useless_tombstones(void) {
    const settings_t settings = {128, 1 << 20, POLICY_TIERING, 4, 10};
    empty_folder();
    store_t *store = open_store(&settings);
    CHECK(put(store, "boto", "pink") && put(store, "zorilla", "far from home") && store_flush(store, &error));
    CHECK(store_delete(store, slice_of("yeti"),
                       &error)); // between them, and the filter knows that it is not there
    CHECK_GOOD(store_flush(store, &error));
    CHECK(store->run_count == 1 && store->costs.tombstones_dropped == 1 && store->costs.flushes == 2);
    CHECK(store_delete(store, slice_of("boto"), &error) && store_delete(store, slice_of("zorilla"), &error));
    CHECK_GOOD(store_compact(store, &error));
    CHECK(store->run_count == 0 && strcmp(get(store, "boto"), "nothing") == 0);
    close_store(store);
    store = open_store(NULL);
    CHECK(store->run_count == 0 && strcmp(get(store, "boto"), "nothing") == 0);
    close_store(store);
    pass("a tombstone of a key that no older file has is not written, and a store can become empty again");
}

static void test_costs(void) {
    const settings_t settings = {256, 2000, POLICY_TIERING, 4, 10};
    empty_folder();
    store_t *store = open_store(&settings);
    uint64_t log_pages = 0, log_bytes = 0, changes = 0, at = LOG_HEADER;
    char key[16];
    while (store->costs.flushes < 3) {
        snprintf(key, sizeof key, "%06d", (int)(changes * 7919 % 1000));
        CHECK(put(store, key, "a value of 20 bytes!"));
        uint64_t size = LOG_RECORD + ENTRY_HEADER + 6 + 20, end = at + size;
        for (uint64_t page = at / 256; page * 256 < end; page++)
            log_pages++;
        log_bytes += size;
        changes++;
        at = store->log.file.size; // a flush starts another log
        CHECK(at == end || at == LOG_HEADER);
    }
    const store_costs_t *costs = &store->costs;
    CHECK(costs->changes == changes && costs->change_bytes == changes * 32);
    CHECK(costs->log_bytes == log_bytes && costs->log_pages == log_pages);
    CHECK(costs->compactions == 0 && costs->compaction_pages == 0 && store->run_count == 3);
    uint64_t pages = 0;
    for (uint32_t i = 0; i < 3; i++)
        pages += run_pages(store->runs[i]);
    CHECK(costs->flush_pages == pages && costs->manifest_pages == 4); // one when the store was created
    CHECK(store_pages_written(costs) == log_pages + pages + 4);
    CHECK(store_bytes(store) == pages * 256 + LOG_HEADER);
    uint64_t before = store->costs.lookup_pages;
    for (uint64_t i = 0; i < changes; i++) {
        snprintf(key, sizeof key, "%06d", (int)(i * 7919 % 1000));
        CHECK(strcmp(get(store, key), "a value of 20 bytes!") == 0);
    }
    uint64_t read = store->costs.lookup_pages - before, mistakes = store->costs.filter_mistakes;
    CHECK(read == changes + mistakes); // one page for each key, and one for each mistake of a filter
    CHECK(mistakes * 20 < changes);
    while (store->costs.flushes < 4) {
        snprintf(key, sizeof key, "%06d", (int)(changes++ * 7919 % 1000));
        CHECK(put(store, key, "a value of 20 bytes!"));
    }
    CHECK(store->run_count == 1 && store->runs[0]->level == 2 && store->costs.compactions == 1);
    CHECK(store->costs.compaction_pages == run_pages(store->runs[0]));
    CHECK(store->costs.pages_merged < store->costs.flush_pages); // not the indexes and the filters
    CHECK(store->costs.pages_merged >= store->runs[0]->entry_pages);
    close_store(store);
    pass("the pages of the log, of the flushes, of the merges and of the lookups are the ones of the files");
}

static bool write_inside(const entry_t *entry, void *context) {
    (void)entry;
    CHECK(!store_put(context, slice_of("boto"), slice_of("blue"), &error));
    CHECK(!store_compact(context, &error));
    return true;
}

static void test_refusals(void) {
    const settings_t settings = {128, 1000, POLICY_LEVELING, 4, 10},
                     wrong = {100, 1000, POLICY_LEVELING, 4, 10};
    empty_folder();
    CHECK(store_open(folder, &wrong, &fast, &error) == NULL && strstr(error.text, "power of two") != NULL);
    empty_folder();
    store_t *store = open_store(&settings);
    char long_key[40] = "";
    memset(long_key, 'k', 33);
    CHECK(!put(store, "", "nobody") && !put(store, long_key, "a key of 33 bytes"));
    CHECK(put(store, long_key + 1, "a key of 32 bytes") && put(store, "boto", ""));
    CHECK(strcmp(get(store, "boto"), "") == 0 && strcmp(get(store, long_key + 1), "a key of 32 bytes") == 0);
    uint8_t *large = calloc(LONGEST_VALUE + 1, 1);
    CHECK(!store_put(store, slice_of("large"), (slice_t){large, LONGEST_VALUE + 1}, &error));
    CHECK_GOOD(store_put(store, slice_of("large"), (slice_t){large, LONGEST_VALUE}, &error));
    free(large);
    CHECK(store->run_count == 1 && store->problem.text[0] == '\0');
    CHECK_GOOD(store_scan(store, (slice_t){0}, (slice_t){0}, write_inside, store, &error));
    CHECK(strcmp(get(store, "boto"), "") == 0);
    int status;
    fflush(stdout);
    pid_t child = fork();
    if (child == 0)
        _exit(store_open(folder, NULL, &fast, &error) == NULL && strstr(error.text, "another program") != NULL
                  ? 0
                  : 1);
    CHECK(waitpid(child, &status, 0) == child && WIFEXITED(status) && WEXITSTATUS(status) == 0);
    close_store(store);
    pass(
        "wrong settings, keys and values, a change in the middle of a scan and a second program are refused");
}

static bool has_file(const char *name) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s", folder, name);
    return access(path, F_OK) == 0;
}

static void add_file(const char *name) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s", folder, name);
    FILE *file = fopen(path, "w");
    CHECK(file != NULL && fputs("not of the store, or not any more\n", file) >= 0 && fclose(file) == 0);
}

static void test_other_files(void) {
    const settings_t settings = {128, 1000, POLICY_LEVELING, 4, 10};
    empty_folder();
    add_file("recipe.txt");
    CHECK(store_open(folder, &settings, &fast, &error) == NULL && has_file("recipe.txt") &&
          !has_file("manifest"));
    empty_folder();
    store_t *store = open_store(&settings);
    CHECK(put(store, "boto", "pink") && store_flush(store, &error));
    close_store(store);
    add_file("000099.run");
    add_file("000098.log");
    add_file("manifest.new");
    add_file("recipe.txt");
    add_file("99.run");
    store = open_store(NULL);
    CHECK(!has_file("000099.run") && !has_file("000098.log") && !has_file("manifest.new"));
    CHECK(has_file("recipe.txt") && has_file("99.run") && strcmp(get(store, "boto"), "pink") == 0);
    close_store(store);
    char path[1024];
    snprintf(path, sizeof path, "%s/manifest", folder);
    CHECK(unlink(path) == 0 && unlink(strcat(strcpy(path, folder), "/recipe.txt")) == 0);
    unlink(strcat(strcpy(path, folder), "/99.run"));
    CHECK(store_open(folder, NULL, &fast, &error) == NULL && strstr(error.text, "no manifest") != NULL);
    CHECK(has_file("000002.run")); // without its manifest, the store is not taken for an empty folder
    pass("files that a crash left are removed, the others stay, and a folder that has no manifest is not "
         "touched");
}

static void test_real_syncs(void) {
    const settings_t settings = {256, 500, POLICY_LEVELING, 2, 10};
    state_t state = {0};
    empty_folder();
    random_state = 9;
    make_keys(20);
    store_t *store = store_open(folder, &settings, NULL, &error);
    for (int i = 0; store != NULL && i < 100; i++) {
        entry_t change = random_change(&state, 100);
        CHECK_GOOD(store_write(store, &change, 1, &error));
        free((void *)change.value.bytes);
    }
    CHECK(store != NULL && store->costs.flushes > 2 && same_state(store, &state, &error));
    if (store != NULL)
        close_store(store);
    pass("the same with the disk asked to sync at each change");
}

int main(void) {
    make_folder();
    test_random_work();
    test_tombstones();
    test_useless_tombstones();
    test_costs();
    test_refusals();
    test_other_files();
    test_real_syncs();
    remove_folder();
    return failures == 0 ? 0 : 1;
}
