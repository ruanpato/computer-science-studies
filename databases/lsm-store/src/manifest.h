// The manifest: the file that says what a store is made of. The settings, the log in use and the sorted
// files, from the newest to the oldest, each one with its level. A file of the folder that is not in the
// manifest is not part of the store: it was being written when the program stopped, or it was going to be
// removed.
//
// It is a text, so that it can be read, and it is never changed. A new one is written to manifest.new,
// synced, and renamed to manifest, which takes the place of the old one in a single step. At any moment the
// folder has the old manifest or the new one, whole, and that is what makes a flush or a compaction happen at
// once.
//
//   lsm-store 1
//   page-size 4096
//   memtable 65536
//   policy leveling
//   fan-out 4
//   bits-per-key 10
//   next 8
//   log 7
//   run 6 level 1 pages 18
//   run 4 level 2 pages 70
//   checksum 5f2a91c3
//
// The checksum is the CRC-32 of the lines before it. next is the number of the next file.
#ifndef MANIFEST_H
#define MANIFEST_H

#include "disk.h"
#include <stdint.h>

typedef enum { POLICY_LEVELING, POLICY_TIERING } policy_t;

typedef struct {
    uint32_t page_size;      // a power of two from 128 to 32768
    uint32_t memtable_bytes; // the size that makes the memtable go to a file
    policy_t policy;
    uint32_t fan_out;      // how many times larger each level is than the one above it
    uint32_t bits_per_key; // of the Bloom filters, 0 for none
} settings_t;

typedef struct {
    uint32_t number, level, pages;
} manifest_run_t;

typedef struct {
    settings_t settings;
    uint32_t next, log;
    manifest_run_t *runs;
    uint32_t run_count;
} manifest_t;

#define MANIFEST_NAME "manifest"
#define NEW_MANIFEST_NAME "manifest.new"

// Says what is wrong with the settings, if something is.
bool settings_check(const settings_t *settings, db_error_t *error);

const char *policy_name(policy_t policy);
bool policy_from_name(const char *name, policy_t *policy);

// Puts a new manifest in the place of the old one. *bytes grows with its size. After false, the old one or
// the new one may be the one that is there after a crash.
bool manifest_write(disk_t *disk, const manifest_t *manifest, uint64_t *bytes, db_error_t *error);

// *exists is false, without an error, when the folder has no manifest.
bool manifest_read(disk_t *disk, manifest_t *manifest, bool *exists, db_error_t *error);
void manifest_free(manifest_t *manifest);

#endif
