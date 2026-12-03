// Several sorted sources seen as one: the memtable and any number of sorted files, from the newest to the
// oldest. Each key comes once, in order, with what the newest source that has it says. A tombstone comes too,
// and the caller decides what to do with it: a range scan hides the key, and a compaction may have to keep
// it.
#ifndef MERGE_H
#define MERGE_H

#include "memtable.h"
#include "run.h"

typedef struct {
    const memtable_node_t *node; // the current one of the memtable, or NULL at its end
    run_cursor_t *cursors;
    uint32_t count;
    bool started;
    slice_t key; // the one that came last, which every source that has it still points to
} merge_t;

// Starts at the first key that is not before from. The table may be NULL. The files are read a page at a
// time, and *pages_read grows with each one.
bool merge_start(merge_t *merge, const memtable_t *table, run_t *const *runs, uint32_t run_count,
                 slice_t from, uint64_t *pages_read, db_error_t *error);

// Gives the next key, or *more false at the end. The entry is valid until the next call.
bool merge_next(merge_t *merge, entry_t *entry, bool *more, db_error_t *error);
void merge_close(merge_t *merge);

#endif
