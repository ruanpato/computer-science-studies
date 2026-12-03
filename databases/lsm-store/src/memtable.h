// The memtable: the newest entries, in memory and in the order of their keys. It is a skip list, a linked
// list where some nodes have links that jump over others:
//
//   level 2   head ----------------------------> jacana ----------------------> end
//   level 1   head ---------> capybara --------> jacana ----------------------> end
//   level 0   head -> boto -> capybara -> caiman... -> jacana -> tapir -------> end
//
// A search goes right while the next key is smaller, and then down. Each node gets its height by chance: one
// in four nodes of a level is also in the level above, so the expected number of comparisons grows with the
// logarithm of the number of keys, in any order of insertion.
#ifndef MEMTABLE_H
#define MEMTABLE_H

#include "entry.h"

typedef struct memtable memtable_t;
typedef struct memtable_node memtable_node_t;

memtable_t *memtable_create(void); // NULL without memory
void memtable_destroy(memtable_t *table);

// Copies the entry into the table, in the place of the one with the same key. A tombstone is an entry like
// the others: it has to stay, because an older file may have the key.
bool memtable_put(memtable_t *table, const entry_t *entry, db_error_t *error);

// The entry of a key, or NULL when the table knows nothing about it.
const entry_t *memtable_get(const memtable_t *table, slice_t key);

// The first node whose key is not before from, and the one after a node; NULL at the end.
const memtable_node_t *memtable_seek(const memtable_t *table, slice_t from);
const memtable_node_t *memtable_next(const memtable_node_t *node);
const entry_t *memtable_entry(const memtable_node_t *node);

// The number of keys, and the bytes that their entries take in a file.
uint64_t memtable_count(const memtable_t *table);
uint64_t memtable_bytes(const memtable_t *table);

#endif
