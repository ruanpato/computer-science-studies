#include "memtable.h"
#include <stdlib.h>
#include <string.h>

enum { MOST_LEVELS = 12 };

struct memtable_node {
    entry_t entry; // its bytes were allocated for it, the key and then the value
    uint8_t *bytes;
    memtable_node_t *next[]; // one for each level of the node
};

struct memtable {
    memtable_node_t *first[MOST_LEVELS];
    uint64_t count, bytes, random;
};

memtable_t *memtable_create(void) {
    memtable_t *table = calloc(1, sizeof *table);
    if (table != NULL)
        table->random = 88172645463325252u; // always the same, so that a run can be repeated
    return table;
}

void memtable_destroy(memtable_t *table) {
    if (table == NULL)
        return;
    for (memtable_node_t *node = table->first[0], *next; node != NULL; node = next) {
        next = node->next[0];
        free(node->bytes);
        free(node);
    }
    free(table);
}

// xorshift64* of George Marsaglia. Two of its bits choose between one more level and no more, so 1 in 4.
static int random_levels(memtable_t *table) {
    table->random ^= table->random >> 12;
    table->random ^= table->random << 25;
    table->random ^= table->random >> 27;
    uint64_t bits = table->random * 2685821657736338717u >> 32;
    int levels = 1;
    for (; levels < MOST_LEVELS && (bits & 3) == 0; bits >>= 2)
        levels++;
    return levels;
}

// Finds the first node whose key is not before key. links, when it is not NULL, gets the link of each level
// that leads to it or jumps over it.
static memtable_node_t *find(const memtable_t *table, slice_t key, memtable_node_t ***links) {
    memtable_node_t *const *from = table->first;
    for (int level = MOST_LEVELS - 1; level >= 0; level--) {
        while (from[level] != NULL && compare_keys(from[level]->entry.key, key) < 0)
            from = from[level]->next;
        if (links != NULL)
            links[level] = (memtable_node_t **)&from[level];
    }
    return from[0];
}

bool memtable_put(memtable_t *table, const entry_t *entry, db_error_t *error) {
    memtable_node_t **links[MOST_LEVELS];
    memtable_node_t *node = find(table, entry->key, links);
    uint32_t key = entry->key.length, value = entry->deleted ? 0 : entry->value.length;
    uint8_t *bytes = malloc((size_t)key + value);
    if (bytes == NULL)
        return fail(error, "there is not enough memory for a value of %u bytes", value);
    memcpy(bytes, entry->key.bytes, key);
    if (value > 0)
        memcpy(bytes + key, entry->value.bytes, value);
    if (node != NULL && compare_keys(node->entry.key, entry->key) == 0) {
        table->bytes -= entry_size(&node->entry);
        free(node->bytes);
    } else {
        int levels = random_levels(table);
        node = malloc(sizeof *node + (size_t)levels * sizeof node->next[0]);
        if (node == NULL) {
            free(bytes);
            return fail(error, "there is not enough memory for another key");
        }
        for (int level = 0; level < levels; level++) {
            node->next[level] = *links[level];
            *links[level] = node;
        }
        table->count++;
    }
    node->bytes = bytes;
    node->entry = (entry_t){{bytes, key}, {bytes + key, value}, entry->deleted};
    table->bytes += entry_size(&node->entry);
    return true;
}

const entry_t *memtable_get(const memtable_t *table, slice_t key) {
    const memtable_node_t *node = find(table, key, NULL);
    return node != NULL && compare_keys(node->entry.key, key) == 0 ? &node->entry : NULL;
}

const memtable_node_t *memtable_seek(const memtable_t *table, slice_t from) {
    return find(table, from, NULL);
}

const memtable_node_t *memtable_next(const memtable_node_t *node) {
    return node->next[0];
}

const entry_t *memtable_entry(const memtable_node_t *node) {
    return &node->entry;
}

uint64_t memtable_count(const memtable_t *table) {
    return table->count;
}

uint64_t memtable_bytes(const memtable_t *table) {
    return table->bytes;
}
