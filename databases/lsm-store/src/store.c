#include "store.h"
#include "merge.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

const settings_t default_settings = {
    .page_size = 4096, .memtable_bytes = 65536, .policy = POLICY_LEVELING, .fan_out = 4, .bits_per_key = 10};

uint64_t store_pages_written(const store_costs_t *costs) {
    return costs->log_pages + costs->flush_pages + costs->compaction_pages + costs->manifest_pages;
}

uint64_t store_bytes(const store_t *store) {
    uint64_t bytes = store->log.file.size;
    for (uint32_t i = 0; i < store->run_count; i++)
        bytes += (uint64_t)run_pages(store->runs[i]) * store->settings.page_size;
    return bytes;
}

// A flushed memtable is a little larger than its limit, so a level takes half a memtable more.
uint64_t store_capacity(const settings_t *settings, uint32_t level) {
    uint64_t capacity = settings->memtable_bytes;
    for (; level > 0 && capacity < UINT64_MAX / 128; level--)
        capacity *= settings->fan_out;
    return capacity + settings->memtable_bytes / 2;
}

// Writes the manifest of a store with these files.
static bool write_manifest(store_t *store, run_t *const *runs, uint32_t count, uint32_t log,
                           db_error_t *error) {
    uint64_t bytes = 0, size = store->settings.page_size;
    manifest_t manifest = {store->settings, store->next, log,
                           calloc((size_t)count + 1, sizeof *manifest.runs), count};
    if (manifest.runs == NULL)
        return fail(error, "there is not enough memory for the manifest");
    for (uint32_t i = 0; i < count; i++)
        manifest.runs[i] = (manifest_run_t){runs[i]->number, runs[i]->level, run_pages(runs[i])};
    bool good = manifest_write(&store->disk, &manifest, &bytes, error);
    store->costs.manifest_pages += (bytes + size - 1) / size;
    manifest_free(&manifest);
    return good;
}

// Opening

typedef struct {
    store_t *store;
    const manifest_t *manifest; // NULL when the folder has none
} folder_t;

// Whether a name is the one of a file of the store, and which.
static bool is_ours(const char *name, uint32_t *number, bool *is_log) {
    char expected[LONGEST_FILE_NAME + 1];
    *number = (uint32_t)strtoul(name, NULL, 10);
    log_name(*number, expected);
    *is_log = strcmp(name, expected) == 0;
    run_name(*number, expected);
    return *is_log || strcmp(name, expected) == 0;
}

// Removes a file that was being written when the program stopped, or that should have been removed.
static bool remove_stray(const char *name, void *context, db_error_t *error) {
    const folder_t *folder = context;
    uint32_t number;
    bool is_log;
    if (strcmp(name, NEW_MANIFEST_NAME) != 0) {
        if (!is_ours(name, &number, &is_log) || (is_log && number == folder->manifest->log))
            return true;
        for (uint32_t i = 0; i < folder->manifest->run_count && !is_log; i++)
            if (number == folder->manifest->runs[i].number)
                return true;
    }
    return disk_remove(&folder->store->disk, name, error);
}

// A folder without a manifest has to be empty, or have what is left of a store that was being created. If it
// has anything else, somebody may have lost a manifest, and the files are not to be touched.
static bool refuse_files(const char *name, void *context, db_error_t *error) {
    const folder_t *folder = context;
    char first_log[LONGEST_FILE_NAME + 1];
    disk_file_t file;
    log_name(1, first_log);
    if (strcmp(name, NEW_MANIFEST_NAME) == 0)
        return true;
    if (strcmp(name, first_log) == 0) {
        if (!disk_open_file(&folder->store->disk, name, &file, NULL, error))
            return false;
        uint64_t size = file.size;
        disk_close_file(&file);
        if (size <= LOG_HEADER)
            return true;
    }
    return fail(error, "%s has no manifest and is not empty: there is %s. Choose another folder",
                folder->store->disk.folder, name);
}

static bool remove_leftover(const char *name, void *context, db_error_t *error) {
    return disk_remove(context, name, error);
}

static bool create_files(store_t *store, db_error_t *error) {
    folder_t folder = {store, NULL};
    store->created = true;
    store->next = 2;
    return settings_check(&store->settings, error) && disk_list(&store->disk, refuse_files, &folder, error) &&
           disk_list(&store->disk, remove_leftover, &store->disk, error) &&
           log_create(&store->log, &store->disk, 1, error) && disk_sync_folder(&store->disk, error) &&
           write_manifest(store, NULL, 0, 1, error);
}

static bool take_change(const entry_t *change, void *context, db_error_t *error) {
    store_t *store = context;
    store->log_changes++;
    if (change->key.length > longest_key(store->settings.page_size))
        return fail(error, "%s/%s is damaged: it has a key of %" PRIu32 " bytes", store->disk.folder,
                    store->log.file.name, change->key.length);
    return memtable_put(store->memtable, change, error);
}

static bool open_files(store_t *store, const manifest_t *manifest, db_error_t *error) {
    folder_t folder = {store, manifest};
    store->settings = manifest->settings;
    store->next = manifest->next;
    store->runs = calloc((size_t)manifest->run_count + 1, sizeof *store->runs);
    if (store->runs == NULL)
        return fail(error, "there is not enough memory to open %s", store->disk.folder);
    for (uint32_t i = 0; i < manifest->run_count; i++) {
        const manifest_run_t *run = &manifest->runs[i];
        store->runs[i] = run_open(&store->disk, run->number, store->settings.page_size, run->pages, error);
        if (store->runs[i] == NULL)
            return false;
        store->runs[i]->level = run->level;
        store->run_count++;
    }
    return log_open(&store->log, &store->disk, manifest->log, take_change, store, &store->log_dropped,
                    error) &&
           disk_list(&store->disk, remove_stray, &folder, error);
}

static void destroy(store_t *store) {
    for (uint32_t i = 0; i < store->run_count; i++)
        run_close(store->runs[i]);
    free(store->runs);
    memtable_destroy(store->memtable);
    log_close(&store->log);
    disk_close(&store->disk);
    free(store);
}

store_t *store_open(const char *folder, const settings_t *settings, const disk_t *options,
                    db_error_t *error) {
    store_t *store = calloc(1, sizeof *store);
    manifest_t manifest = {0};
    bool exists;
    if (store == NULL || (store->memtable = memtable_create()) == NULL) {
        fail(error, "there is not enough memory to open %s", folder);
        free(store);
        return NULL;
    }
    if (options != NULL)
        store->disk = *options;
    store->settings = settings == NULL ? default_settings : *settings;
    store->log.file.descriptor = -1;
    bool good = disk_open(&store->disk, folder, error) &&
                manifest_read(&store->disk, &manifest, &exists, error) &&
                (exists ? open_files(store, &manifest, error) : create_files(store, error));
    manifest_free(&manifest);
    if (good)
        return store;
    destroy(store);
    return NULL;
}

bool store_close(store_t *store, db_error_t *error) {
    // After a problem nobody knows how the log ends, and the next one to open it will see.
    bool good = store->problem.text[0] != '\0' || log_finish(&store->log, error);
    destroy(store);
    return good;
}

// Merging

// Whether a file from the position on may have the key. The answer "no" is always right, and then a tombstone
// has nothing to hide any more.
static bool older_may_have(const store_t *store, uint32_t position, slice_t key) {
    for (; position < store->run_count; position++)
        if (run_guess(store->runs[position], key) == KEY_POSSIBLE)
            return true;
    return false;
}

// Writes the merge of the memtable, when table is not NULL, and of count files from first on, to a new file.
// *result is NULL when nothing was left to write.
static bool write_merge(store_t *store, const memtable_t *table, uint32_t first, uint32_t count,
                        uint64_t *pages_read, run_t **result, db_error_t *error) {
    uint64_t taken = table == NULL ? 0 : memtable_count(table);
    for (uint32_t i = first; i < first + count; i++)
        taken += store->runs[i]->entries;
    uint32_t number = store->next++;
    run_writer_t writer = {.file.descriptor = -1};
    merge_t merge;
    entry_t entry;
    bool more, good = merge_start(&merge, table, store->runs + first, count, (slice_t){0}, pages_read, error);
    while (good && (good = merge_next(&merge, &entry, &more, error)) && more) {
        if (entry.deleted &&
            (store->drop_tombstones_early || !older_may_have(store, first + count, entry.key))) {
            store->costs.tombstones_dropped++;
            continue;
        }
        if (writer.page == NULL)
            good = writer_start(&writer, &store->disk, number, store->settings.page_size,
                                store->settings.bits_per_key, error);
        good = good && writer_add(&writer, &entry, error);
    }
    merge_close(&merge);
    *result = NULL;
    store->costs.entries_dropped += taken - writer.entries;
    if (good && writer.page != NULL) {
        good = writer_finish(&writer, error);
        uint32_t pages = writer.page_number;
        writer_close(&writer);
        *result = good ? run_open(&store->disk, number, store->settings.page_size, pages, error) : NULL;
        return *result != NULL;
    }
    writer_close(&writer);
    return good;
}

// Puts a file, or nothing, in the place of count files from first on, and log in the place of the log in use.
// The new files are on the disk, and the manifest makes them part of the store. Only after it are the old
// ones removed: until then a crash goes back to them. *installed says whether the store changed, which it may
// have done before something failed.
static bool install(store_t *store, uint32_t first, uint32_t count, run_t *run, const write_log_t *log,
                    bool *installed, db_error_t *error) {
    uint32_t after = store->run_count - first - count, new_count = first + (run != NULL) + after;
    run_t **runs = calloc((size_t)new_count + 1, sizeof *runs);
    *installed = false;
    if (runs == NULL)
        return fail(error, "there is not enough memory for the list of files");
    if (first > 0)
        memcpy(runs, store->runs, first * sizeof *runs);
    if (run != NULL)
        runs[first] = run;
    if (after > 0)
        memcpy(runs + new_count - after, store->runs + first + count, after * sizeof *runs);
    if (!disk_sync_folder(&store->disk, error) ||
        !write_manifest(store, runs, new_count, log == NULL ? store->log.number : log->number, error)) {
        free(runs);
        return false;
    }
    run_t **old_runs = store->runs;
    write_log_t old_log = store->log;
    store->runs = runs;
    store->run_count = new_count;
    *installed = true;
    bool good = true;
    if (log != NULL) {
        store->log = *log;
        log_close(&old_log);
        good = disk_remove(&store->disk, old_log.file.name, error);
    }
    for (uint32_t i = first; i < first + count; i++) {
        good = good && disk_remove(&store->disk, old_runs[i]->file.name, error);
        run_close(old_runs[i]);
    }
    free(old_runs);
    return good;
}

// Merges count files from first on into one file of a level. A file alone only changes its level.
static bool compact(store_t *store, uint32_t first, uint32_t count, uint32_t level, db_error_t *error) {
    run_t *run;
    bool installed;
    if (count == 1 && store->runs[first]->level != level) {
        uint32_t old_level = store->runs[first]->level;
        store->runs[first]->level = level;
        store->costs.moves++;
        if (write_manifest(store, store->runs, store->run_count, store->log.number, error))
            return true;
        store->runs[first]->level = old_level;
        return false;
    }
    if (!write_merge(store, NULL, first, count, &store->costs.pages_merged, &run, error))
        return false;
    store->costs.compactions++;
    if (run != NULL) {
        run->level = level;
        store->costs.compaction_pages += run_pages(run);
    }
    bool good = install(store, first, count, run, NULL, &installed, error);
    if (!installed)
        run_close(run);
    return good;
}

// Finds the first level that has too much. Returns false when none has.
static bool choose(const store_t *store, uint32_t *first, uint32_t *count, uint32_t *level) {
    for (uint32_t start = 0, end; start < store->run_count; start = end) {
        uint64_t bytes = 0;
        *level = store->runs[start]->level;
        for (end = start; end < store->run_count && store->runs[end]->level == *level; end++)
            bytes += store->runs[end]->bytes;
        *first = start;
        *count = end - start;
        if (store->settings.policy == POLICY_TIERING) {
            if (*count < store->settings.fan_out)
                continue;
            ++*level;
            return true;
        }
        if (*count == 1 && bytes <= store_capacity(&store->settings, *level))
            continue;
        // What does not fit in a level goes to the next one, together with what is there, in a single merge.
        while (bytes > store_capacity(&store->settings, *level))
            for (++*level; end < store->run_count && store->runs[end]->level == *level; end++)
                bytes += store->runs[end]->bytes;
        *count = end - start;
        return true;
    }
    return false;
}

static bool settle(store_t *store, db_error_t *error) {
    uint32_t first, count, level;
    while (choose(store, &first, &count, &level))
        if (!compact(store, first, count, level, error))
            return false;
    return true;
}

static bool flush_memtable(store_t *store, db_error_t *error) {
    memtable_t *empty = memtable_create();
    write_log_t log = {.file.descriptor = -1};
    run_t *run = NULL;
    uint64_t none = 0;
    bool installed = false;
    if (empty == NULL)
        return fail(error, "there is not enough memory for a new memtable");
    bool good = write_merge(store, store->memtable, 0, 0, &none, &run, error) &&
                log_create(&log, &store->disk, store->next++, error);
    if (run != NULL)
        run->level = 1;
    good = good && install(store, 0, 0, run, &log, &installed, error);
    if (!installed) { // the memtable and its log stay
        run_close(run);
        log_close(&log);
        memtable_destroy(empty);
        return good;
    }
    store->costs.flushes++;
    store->costs.flush_pages += run == NULL ? 0 : run_pages(run);
    memtable_destroy(store->memtable);
    store->memtable = empty;
    return good;
}

// After a failure the store refuses changes, because nobody knows which of the files are on the disk.
static bool refuse_from_now_on(store_t *store, const db_error_t *error) {
    store->problem = *error;
    return false;
}

static bool may_change(const store_t *store, db_error_t *error) {
    if (store->scanning)
        return fail(error, "a scan is reading the store, and it cannot change before the end");
    return store->problem.text[0] == '\0' ||
           fail(error, "the store refuses changes until it is opened again, because of this: %.400s",
                store->problem.text);
}

bool store_flush(store_t *store, db_error_t *error) {
    if (!may_change(store, error))
        return false;
    if ((memtable_count(store->memtable) == 0 || flush_memtable(store, error)) && settle(store, error))
        return true;
    return refuse_from_now_on(store, error);
}

bool store_compact(store_t *store, db_error_t *error) {
    if (!may_change(store, error))
        return false;
    if (memtable_count(store->memtable) > 0 && !flush_memtable(store, error))
        return refuse_from_now_on(store, error);
    uint32_t count = store->run_count, level = 1;
    if (count == 0 || (count == 1 && store->runs[0]->tombstones == 0))
        return true;
    uint64_t bytes = 0;
    for (uint32_t i = 0; i < count; i++)
        bytes += store->runs[i]->bytes;
    if (store->settings.policy == POLICY_TIERING)
        level = store->runs[count - 1]->level;
    else
        while (bytes > store_capacity(&store->settings, level))
            level++;
    if (count == 1)
        level = store->runs[0]->level; // written again, and not moved
    return compact(store, 0, count, level, error) || refuse_from_now_on(store, error);
}

// Changes

bool store_write(store_t *store, const entry_t *changes, uint32_t count, db_error_t *error) {
    uint32_t longest = longest_key(store->settings.page_size);
    uint64_t before = store->log.file.size, size = store->settings.page_size;
    if (!may_change(store, error))
        return false;
    for (uint32_t i = 0; i < count; i++) {
        if (changes[i].key.length == 0 || changes[i].key.length > longest)
            return fail(error, "a key has from 1 to %" PRIu32 " bytes, and this one has %" PRIu32, longest,
                        changes[i].key.length);
        if (!changes[i].deleted && changes[i].value.length > LONGEST_VALUE)
            return fail(error, "a value has up to %u bytes, and this one has %" PRIu32, LONGEST_VALUE,
                        changes[i].value.length);
    }
    if (count == 0)
        return true;
    if (!log_write(&store->log, changes, count, error))
        return refuse_from_now_on(store, error);
    store->costs.log_bytes += store->log.file.size - before;
    store->costs.log_pages += (store->log.file.size - 1) / size - before / size + 1;
    for (uint32_t i = 0; i < count; i++) {
        if (!memtable_put(store->memtable, &changes[i], error))
            return refuse_from_now_on(store, error);
        store->costs.changes++;
        store->costs.change_bytes += entry_size(&changes[i]);
    }
    return memtable_bytes(store->memtable) < store->settings.memtable_bytes || store_flush(store, error);
}

bool store_put(store_t *store, slice_t key, slice_t value, db_error_t *error) {
    return store_write(store, &(entry_t){key, value, false}, 1, error);
}

bool store_delete(store_t *store, slice_t key, db_error_t *error) {
    return store_write(store, &(entry_t){.key = key, .deleted = true}, 1, error);
}

// Lookups

static void tell(look_visitor_t visit, void *context, look_t look) {
    if (visit != NULL)
        visit(&look, context);
}

static bool look_in_run(store_t *store, const run_t *run, slice_t key, buffer_t *buffer, entry_t *entry,
                        look_t *look, db_error_t *error) {
    bool found;
    guess_t guess = run_guess(run, key);
    *look = (look_t){run, guess == KEY_OUTSIDE ? LOOK_OUTSIDE : LOOK_REFUSED, 0};
    store->costs.filter_no += guess == KEY_REFUSED;
    if (guess != KEY_POSSIBLE)
        return true;
    if (!run_get(run, key, buffer, entry, &found, &look->pages, error))
        return false;
    store->costs.lookup_pages += look->pages;
    if (run->filter.bits > 0) {
        store->costs.filter_yes++;
        store->costs.filter_mistakes += !found;
    }
    look->result = !found ? LOOK_NOT_THERE : entry->deleted ? LOOK_DELETED : LOOK_FOUND;
    return true;
}

bool store_get(store_t *store, slice_t key, buffer_t *buffer, slice_t *value, bool *found,
               look_visitor_t visit, void *context, db_error_t *error) {
    const entry_t *newest = memtable_get(store->memtable, key);
    look_t look = {NULL, newest == NULL ? LOOK_NOT_THERE : newest->deleted ? LOOK_DELETED : LOOK_FOUND, 0};
    entry_t entry = {0};
    if (newest != NULL)
        entry = *newest;
    tell(visit, context, look);
    store->costs.lookups++;
    for (uint32_t i = 0; i < store->run_count && look.result < LOOK_DELETED; i++) {
        if (!look_in_run(store, store->runs[i], key, buffer, &entry, &look, error))
            return false;
        tell(visit, context, look);
    }
    *found = look.result == LOOK_FOUND;
    *value = *found ? entry.value : (slice_t){0};
    return true;
}

bool store_scan(store_t *store, slice_t from, slice_t to, entry_visitor_t visit, void *context,
                db_error_t *error) {
    merge_t merge;
    entry_t entry;
    bool more, was_scanning = store->scanning;
    store->scanning = true;
    store->costs.scans++;
    bool good = merge_start(&merge, store->memtable, store->runs, store->run_count, from,
                            &store->costs.scan_pages, error);
    while (good && (good = merge_next(&merge, &entry, &more, error)) && more) {
        if (to.length > 0 && compare_keys(entry.key, to) >= 0)
            break;
        if (!entry.deleted && !visit(&entry, context))
            break;
    }
    merge_close(&merge);
    store->scanning = was_scanning;
    return good;
}

// Checking

bool store_check(const store_t *store, db_error_t *error) {
    for (uint32_t i = 0; i < store->run_count; i++)
        if (!run_check(store->runs[i], error))
            return false;
    return true;
}

bool store_is_settled(const store_t *store) {
    uint32_t first, count, level;
    return !choose(store, &first, &count, &level);
}
