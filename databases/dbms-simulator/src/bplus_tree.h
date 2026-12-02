// A B+ tree in the pages of a file: the index of a table. It keeps, in order, the value of a column together
// with the place of the row that has it. Two rows can have the same value, and the place makes the keys
// different from each other.
//
// The keys are all in the leaves, which are linked from left to right. The inner pages hold copies of some
// keys, the separators, that only say which way to go:
//
//   1. every page but the root has at least half of the keys that fit in it;
//   2. the keys of a page are in ascending order. Those of the child before a separator come before it, and
//      those of the child after it are equal to it or come after it;
//   3. all the leaves are on level 0, and a child is one level below its parent.
//
// A B-tree keeps each key once, with its row, in any level. The one of data-structures/b-tree works like
// that.
#ifndef BPLUS_TREE_H
#define BPLUS_TREE_H

#include "paged_file.h"

typedef struct {
    int64_t value;
    uint32_t page; // where the row is
    uint16_t slot;
} tree_key_t;

// Negative when a comes before b, zero when they are equal, positive when a comes after b.
int tree_compare(const tree_key_t *a, const tree_key_t *b);

// Makes the empty tree of a file that was just created: a root that is a leaf without keys.
bool tree_start(paged_file_t *file, db_error_t *error);

uint32_t tree_root(const paged_file_t *file);

// Adds a key, splitting each page that has no room for what it gets. A key that is already there is an error.
bool tree_insert(paged_file_t *file, const tree_key_t *key, db_error_t *error);

// Removes a key. A page left with too few keys gets one from a sibling, or joins it. A key that is not there
// is an error: the table and its index should agree.
bool tree_delete(paged_file_t *file, const tree_key_t *key, db_error_t *error);

// Calls visit with every key whose value is from first to last, both included, in ascending order. visit
// returns false to stop, which is not an error by itself.
typedef bool (*tree_visitor_t)(const tree_key_t *key, void *context);
bool tree_range(paged_file_t *file, int64_t first, int64_t last, tree_visitor_t visit, void *context,
                db_error_t *error);

// Calls visit with every page, level by level and from left to right, with what it needs to draw it. The page
// is valid during the visit.
typedef void (*tree_page_visitor_t)(uint32_t number, const uint8_t *page, void *context);
bool tree_level_order(paged_file_t *file, tree_page_visitor_t visit, void *context, db_error_t *error);

// The key at a position of a leaf or of an inner page, and the child at a position of an inner page.
tree_key_t tree_key_at(const uint8_t *page, int position);
uint32_t tree_child_at(const uint8_t *page, int position);

// Checks every rule above, the links between the leaves and the number of keys. used has one byte for each
// page of the file: the check sets the byte of each page of the tree, and fails when it was already set.
bool tree_check(paged_file_t *file, uint8_t *used, db_error_t *error);

#endif
