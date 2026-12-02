// A B-tree: a search tree whose nodes hold many keys, so that it is only a few levels deep. It maps whole
// numbers to 64-bit values, as an index maps the key of a record to the place where the record is.
//
// With minimum degree t, which is at least 2:
//
//   1. a node has at most 2t - 1 keys, in ascending order, and every node but the root has at least t - 1;
//   2. a node with k keys is a leaf or has k + 1 children, and the keys of child i are between the keys i - 1
//   and i of
//      the node;
//   3. all the leaves are on the same level.
//
// This header is the whole interface: the nodes are known only to b_tree.c, so the same operations could work
// on nodes that are pages of a file. A node stands for one of those pages, and the operations that only go
// down the tree say how many nodes they read.
//
//     b_tree_t *index = b_tree_create(64);
//     b_tree_insert(index, 1984, 7);
//     uint64_t row;
//     if (b_tree_search(index, 1984, &row, NULL)) { ... }
//     b_tree_destroy(index);
#ifndef B_TREE_H
#define B_TREE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define B_TREE_LARGEST_DEGREE 65536

typedef struct b_tree b_tree_t;

typedef struct {
    int key;
    uint64_t value;
} b_tree_entry_t;

typedef enum { B_TREE_INSERTED, B_TREE_ALREADY_THERE, B_TREE_NO_MEMORY } b_tree_result_t;

// Starts an empty tree with a minimum degree from 2 to B_TREE_LARGEST_DEGREE. Returns NULL for another degree
// and when there is no memory.
b_tree_t *b_tree_create(int minimum_degree);

// Frees the tree. NULL is accepted.
void b_tree_destroy(b_tree_t *tree);

// Adds a key with its value. A key that is already there keeps the value it has. Without memory, the tree
// keeps the keys it had. One way down, splitting each full node before going into it. O(t log_t n).
b_tree_result_t b_tree_insert(b_tree_t *tree, int key, uint64_t value);

// Finds a key and copies its value to *value. When nodes_read is not NULL, it receives how many nodes the
// search looked at, found or not. Both pointers can be NULL. O(log n) comparisons in O(log_t n) nodes.
bool b_tree_search(const b_tree_t *tree, int key, uint64_t *value, int *nodes_read);

// Removes a key. Returns false when it is not there. One way down, giving each node one key more than the
// minimum before going into it: from a sibling that can spare it, or by a merge. O(t log_t n).
bool b_tree_remove(b_tree_t *tree, int key);

// Calls visit with every entry whose key is from first to last, both included, in ascending order, and
// returns how many nodes it read. From INT_MIN to INT_MAX, it is the in-order traversal of the whole tree.
// O(t log_t n) besides the entries visited.
int b_tree_range(const b_tree_t *tree, int first, int last,
                 void (*visit)(const b_tree_entry_t *entry, void *context), void *context);

// What a visit in level order knows about a node. The entries are valid during the visit.
typedef struct {
    const b_tree_entry_t *entries;
    int count;
    int level;  // 0 for the root
    int number; // the order of the visit, from 0
    int parent; // the number of the parent, or -1 for the root
    int child;  // which child of the parent it is, from 0
} b_tree_view_t;

// Calls visit with every node, level by level, from left to right. It keeps the nodes to visit in a queue.
// Returns false when there is no memory for the queue; the nodes visited until then were right. An empty tree
// has one node, without entries. O(n).
bool b_tree_level_order(const b_tree_t *tree, void (*visit)(const b_tree_view_t *node, void *context),
                        void *context);

typedef struct {
    size_t keys;
    size_t nodes;
    int levels; // the nodes on every path from the root to a leaf, and the most that a search reads
    // Since the tree started:
    unsigned long splits;  // full nodes cut in two
    unsigned long borrows; // keys that a node got from a sibling
    unsigned long merges;  // pairs of siblings joined in one node
} b_tree_stats_t;

// O(1).
b_tree_stats_t b_tree_stats(const b_tree_t *tree);

// Checks the number of keys of each node, their order, the level of the leaves and the counts of
// b_tree_stats(). Returns NULL when everything holds, and otherwise says what does not. O(n).
const char *b_tree_check(const b_tree_t *tree);

#endif
