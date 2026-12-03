#include "merge.h"
#include <stdlib.h>

bool merge_start(merge_t *merge, const memtable_t *table, run_t *const *runs, uint32_t run_count,
                 slice_t from, uint64_t *pages_read, db_error_t *error) {
    *merge = (merge_t){.node = table == NULL ? NULL : memtable_seek(table, from)};
    merge->cursors = calloc((size_t)run_count + 1, sizeof *merge->cursors);
    if (merge->cursors == NULL)
        return fail(error, "there is not enough memory to read %u files together", run_count);
    for (uint32_t i = 0; i < run_count; i++) {
        merge->count++;
        if (!cursor_start(&merge->cursors[i], runs[i], from, pages_read, error))
            return false;
    }
    return true;
}

// Moves every source that is at the key that came last.
static bool leave_key(merge_t *merge, db_error_t *error) {
    // The key belongs to one of the sources, whose turn has to be the last one.
    run_cursor_t *owner = NULL;
    for (uint32_t i = 0; i < merge->count; i++) {
        run_cursor_t *cursor = &merge->cursors[i];
        if (cursor->at_end || compare_keys(cursor->entry.key, merge->key) != 0)
            continue;
        if (cursor->entry.key.bytes == merge->key.bytes)
            owner = cursor;
        else if (!cursor_next(cursor, error))
            return false;
    }
    if (merge->node != NULL && compare_keys(memtable_entry(merge->node)->key, merge->key) == 0)
        merge->node = memtable_next(merge->node);
    return owner == NULL || cursor_next(owner, error);
}

bool merge_next(merge_t *merge, entry_t *entry, bool *more, db_error_t *error) {
    if (merge->started && !leave_key(merge, error))
        return false;
    merge->started = true;
    *more = merge->node != NULL;
    if (*more)
        *entry = *memtable_entry(merge->node);
    // A source takes the place of a newer one only with a smaller key, so that the newest one wins.
    for (uint32_t i = 0; i < merge->count; i++)
        if (!merge->cursors[i].at_end &&
            (!*more || compare_keys(merge->cursors[i].entry.key, entry->key) < 0)) {
            *entry = merge->cursors[i].entry;
            *more = true;
        }
    merge->key = entry->key;
    if (!*more)
        merge->started = false;
    return true;
}

void merge_close(merge_t *merge) {
    for (uint32_t i = 0; i < merge->count; i++)
        cursor_close(&merge->cursors[i]);
    free(merge->cursors);
    *merge = (merge_t){0};
}
