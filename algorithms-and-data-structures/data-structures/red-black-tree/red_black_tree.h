// A set of whole numbers in a red-black tree: a binary search tree whose nodes are red or black, under rules
// that keep its height below 2 log2(n + 1).
//
//   1. the root is black, and so are the empty subtrees;
//   2. a red node has no red child;
//   3. every path from a node down to an empty subtree passes through the same number of black nodes.
//
// Searching, inserting and removing take O(log n). An insertion makes at most 2 rotations and a removal at
// most 3.
#ifndef RED_BLACK_TREE_H
#define RED_BLACK_TREE_H

#include <stdbool.h>
#include <stddef.h>

typedef struct red_black_node red_black_node_t;

typedef struct {
    red_black_node_t *root;
    size_t count;            // the keys in the tree
    unsigned long rotations; // since the tree started
    unsigned long recolours; // nodes that changed colour, since the tree started
} red_black_tree_t;

typedef enum { RED_BLACK_INSERTED, RED_BLACK_ALREADY_THERE, RED_BLACK_NO_MEMORY } red_black_result_t;

// Starts an empty tree. It allocates nothing.
void red_black_init(red_black_tree_t *tree);
void red_black_free(red_black_tree_t *tree);

// Adds a key. A key that is already there is not added again, and without memory nothing changes. O(log n).
red_black_result_t red_black_insert(red_black_tree_t *tree, int key);

// Removes a key. Returns false when it is not there. O(log n).
bool red_black_remove(red_black_tree_t *tree, int key);

// O(log n).
bool red_black_contains(const red_black_tree_t *tree, int key);

// The number of edges from the root to the deepest node, or -1 for an empty tree. O(n).
int red_black_height(const red_black_tree_t *tree);

// Calls visit with every key, in ascending order. O(n).
void red_black_in_order(const red_black_tree_t *tree, void (*visit)(int key, void *context), void *context);

// What a visit in level order knows about a node.
typedef struct {
    int key;
    bool red;
    int level;  // 0 for the root
    int number; // the order of the visit, from 0
    int parent; // the number of the parent, or -1 for the root
    bool right; // whether it is the right child of its parent
} red_black_view_t;

// Calls visit with every node, level by level, from left to right. It keeps the nodes to visit in a queue.
// Returns false when there is no memory for the queue; the nodes visited until then were right. O(n).
bool red_black_level_order(const red_black_tree_t *tree,
                           void (*visit)(const red_black_view_t *node, void *context), void *context);

// Checks the rules of the colours, the order of the keys, the links to the parents and the count. Returns
// NULL when all of them hold, and otherwise says which one does not. O(n).
const char *red_black_check(const red_black_tree_t *tree);

#endif
