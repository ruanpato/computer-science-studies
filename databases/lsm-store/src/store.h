// A key-value store on an LSM-tree, a log-structured merge tree. A change goes to the log and to the
// memtable, and nothing else on the disk is touched. When the memtable is large enough, it goes to a new
// sorted file, and a new log takes the place of the old one: that is a flush. The sorted files are in levels,
// and when a level has too much, its files are merged into one: that is a compaction. No file is ever changed
// in its middle.
//
//   memtable and log     the newest entries
//   level 1              files, from the newest to the oldest
//   level 2              files that are older, about fan-out times larger
//   ...
//
// A lookup asks them in this order and stops at the first one that knows the key.
//
// Two policies say when to merge:
//
//   leveling   a level has one file. A new one is merged with it, and when the result is larger than the
//              level may be, with the file of the next level too. A lookup has few files to ask
//   tiering    a level has up to fan-out files. They are merged into one file of the next level. An entry
//              is written about once in each level
#ifndef STORE_H
#define STORE_H

#include "log.h"
#include "manifest.h"
#include "memtable.h"
#include "run.h"

extern const settings_t default_settings;

// What the store did since it was opened. Pages have the page size of the store. What goes to the log counts
// as the pages that it touches: a change of 80 bytes writes one page, and so does the next one, to the same
// page. The log, the memtable, the indexes and the filters are read once, when the store opens, and are not
// counted.
typedef struct {
    uint64_t changes, change_bytes;     // given to store_write(), as the bytes of their entries
    uint64_t log_bytes, log_pages;      //
    uint64_t flushes, flush_pages;      // the pages of the new files
    uint64_t compactions, pages_merged; // read to be merged
    uint64_t compaction_pages;          // written by merges
    uint64_t moves;                     // files that went down a level without being written
    uint64_t manifest_pages;            //
    uint64_t lookups, lookup_pages;     // read by store_get()
    uint64_t scans, scan_pages;         // read by store_scan()
    uint64_t filter_yes, filter_no;     // answers of the filters to store_get()
    uint64_t filter_mistakes;           // yes about a key that the file does not have
    uint64_t entries_dropped;           // overwritten or deleted, in merges
    uint64_t tombstones_dropped;        //
} store_costs_t;

// Pages written for any reason.
uint64_t store_pages_written(const store_costs_t *costs);

typedef struct {
    disk_t disk;
    settings_t settings;
    uint32_t next; // number of the next file
    write_log_t log;
    memtable_t *memtable;
    run_t **runs; // from the newest to the oldest, with levels that do not go back
    uint32_t run_count;
    store_costs_t costs;
    bool created;         // it did not exist
    uint64_t log_dropped; // bytes after the last right record of the log, when it was opened
    uint64_t log_changes; // changes that came from the log
    db_error_t problem;   // why the store refuses changes until it is opened again, or an empty text
    bool scanning;
    bool drop_tombstones_early; // breaks the rule of the tombstones, to show what it is for
} store_t;

// Opens the store of a folder, or creates one with these settings, or with the default ones when they are
// NULL. A store that exists keeps the settings that it was created with. options may have the watcher of the
// disk and without_sync, and may be NULL.
store_t *store_open(const char *folder, const settings_t *settings, const disk_t *options, db_error_t *error);

// Closes the store. The memtable stays in the log. Returns false when the log could not be closed, which
// loses nothing that store_write() promised.
bool store_close(store_t *store, db_error_t *error);

// Makes all the changes or none of them, and returns when they are on the disk. The last change of a key
// wins. After false, the changes may or may not be there when the store opens again, the store refuses others
// until then, and lookups still work.
bool store_write(store_t *store, const entry_t *changes, uint32_t count, db_error_t *error);
bool store_put(store_t *store, slice_t key, slice_t value, db_error_t *error);
bool store_delete(store_t *store, slice_t key, db_error_t *error);

// What each part of the store answered to a lookup.
typedef enum {
    LOOK_OUTSIDE,   // the file has no key so small, or so large
    LOOK_REFUSED,   // the filter says that the file does not have it
    LOOK_NOT_THERE, // it was looked for, and is not there
    LOOK_DELETED,   // there is a tombstone
    LOOK_FOUND
} look_result_t;

typedef struct {
    const run_t *run; // NULL for the memtable
    look_result_t result;
    uint64_t pages;
} look_t;

typedef void (*look_visitor_t)(const look_t *look, void *context);

// Finds the value of a key. It stays valid until the next change, or the next use of the buffer, which the
// caller frees. visit, when it is not NULL, gets what each part answered.
bool store_get(store_t *store, slice_t key, buffer_t *buffer, slice_t *value, bool *found,
               look_visitor_t visit, void *context, db_error_t *error);

// Calls visit with the keys from from to the one before to, in order. An empty from is the beginning, and an
// empty to is the end. visit returns false to stop, which is not an error, and cannot change the store.
typedef bool (*entry_visitor_t)(const entry_t *entry, void *context);
bool store_scan(store_t *store, slice_t from, slice_t to, entry_visitor_t visit, void *context,
                db_error_t *error);

// Writes the memtable to a file, and then does the merges that this asks for. store_write() calls it when the
// memtable is large enough.
bool store_flush(store_t *store, db_error_t *error);

// Flushes and merges everything into one file, without tombstones and without old values.
bool store_compact(store_t *store, db_error_t *error);

// Reads every file and checks the rules of each one.
bool store_check(const store_t *store, db_error_t *error);

// Whether no level has too much. A crash between a flush and the merge that it asks for leaves one that has,
// and the next flush does that merge: opening a store does not need room on the disk.
bool store_is_settled(const store_t *store);

// Bytes of the files, the log included.
uint64_t store_bytes(const store_t *store);

// Bytes that a level may have before it is merged with the next one.
uint64_t store_capacity(const settings_t *settings, uint32_t level);

#endif
