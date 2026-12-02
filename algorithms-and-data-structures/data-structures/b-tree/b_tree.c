#include "b_tree.h"
#include "../queue-and-deque/queue.h"
#include <stdlib.h>
#include <string.h>

// Entries and children are in the same block as the node: 2t - 1 entries, and then, unless it is a leaf, 2t
// children.
typedef struct node {
    int count;              // the keys in the node
    struct node **children; // NULL in a leaf
    b_tree_entry_t entries[];
} node_t;

struct b_tree {
    int degree; // the minimum degree, t
    node_t *root;
    b_tree_stats_t stats;
};

static int most_keys(const b_tree_t *tree) {
    return 2 * tree->degree - 1;
}

static int fewest_keys(const b_tree_t *tree) {
    return tree->degree - 1;
}

static node_t *new_node(b_tree_t *tree, bool leaf) {
    size_t entries = (size_t)most_keys(tree) * sizeof(b_tree_entry_t);
    node_t *node = malloc(sizeof *node + entries + (leaf ? 0 : 2 * (size_t)tree->degree * sizeof(node_t *)));
    if (node == NULL)
        return NULL;
    node->count = 0;
    node->children = leaf ? NULL : (node_t **)(void *)(node->entries + most_keys(tree));
    tree->stats.nodes++;
    return node;
}

static void free_node(b_tree_t *tree, node_t *node) {
    free(node);
    tree->stats.nodes--;
}

// Opens a gap in the entries of a node, and closes one. The children are moved apart, since what goes in or
// out with an entry is sometimes the child before it and sometimes the one after it.
static void open_entry(node_t *node, int position) {
    memmove(node->entries + position + 1, node->entries + position,
            (size_t)(node->count - position) * sizeof(b_tree_entry_t));
}

static void close_entry(node_t *node, int position) {
    memmove(node->entries + position, node->entries + position + 1,
            (size_t)(node->count - position - 1) * sizeof(b_tree_entry_t));
}

static void open_child(node_t *node, int position) {
    memmove(node->children + position + 1, node->children + position,
            (size_t)(node->count + 1 - position) * sizeof(node_t *));
}

static void close_child(node_t *node, int position) {
    memmove(node->children + position, node->children + position + 1,
            (size_t)(node->count - position) * sizeof(node_t *));
}

// The position of the first key of a node that is not smaller than key, or its count when all of them are.
// Binary search.
static int position_of(const node_t *node, int key) {
    int first = 0, last = node->count;
    while (first < last) {
        int middle = first + (last - first) / 2;
        if (node->entries[middle].key < key)
            first = middle + 1;
        else
            last = middle;
    }
    return first;
}

static bool has_key_at(const node_t *node, int position, int key) {
    return position < node->count && node->entries[position].key == key;
}

// Cuts a full child in two: its middle entry goes up to the parent, which is not full, between the two
// halves. Returns false, and changes nothing, when there is no memory for the new node.
static bool split_child(b_tree_t *tree, node_t *parent, int position) {
    node_t *left = parent->children[position];
    node_t *right = new_node(tree, left->children == NULL);
    if (right == NULL)
        return false;
    int kept = fewest_keys(tree);
    memcpy(right->entries, left->entries + kept + 1, (size_t)kept * sizeof(b_tree_entry_t));
    if (left->children != NULL)
        memcpy(right->children, left->children + kept + 1, (size_t)(kept + 1) * sizeof(node_t *));
    left->count = right->count = kept;
    open_entry(parent, position);
    open_child(parent, position + 1);
    parent->entries[position] = left->entries[kept];
    parent->children[position + 1] = right;
    parent->count++;
    tree->stats.splits++;
    return true;
}

// The tree grows at the root: a full root becomes the only child of a new one, and is split.
static bool split_root(b_tree_t *tree) {
    node_t *root = new_node(tree, false);
    if (root == NULL)
        return false;
    root->children[0] = tree->root;
    if (!split_child(tree, root, 0)) {
        free_node(tree, root);
        return false;
    }
    tree->root = root;
    tree->stats.levels++;
    return true;
}

b_tree_result_t b_tree_insert(b_tree_t *tree, int key, uint64_t value) {
    if (tree->root->count == most_keys(tree) && !split_root(tree))
        return B_TREE_NO_MEMORY;
    node_t *node = tree->root;
    for (;;) { // node is not full here
        int position = position_of(node, key);
        if (has_key_at(node, position, key))
            return B_TREE_ALREADY_THERE;
        if (node->children == NULL) {
            open_entry(node, position);
            node->entries[position] = (b_tree_entry_t){key, value};
            node->count++;
            tree->stats.keys++;
            return B_TREE_INSERTED;
        }
        if (node->children[position]->count == most_keys(tree)) {
            if (!split_child(tree, node, position))
                return B_TREE_NO_MEMORY;
            if (node->entries[position].key == key) // the key was in the middle of the child
                return B_TREE_ALREADY_THERE;
            if (node->entries[position].key < key)
                position++;
        }
        node = node->children[position];
    }
}

bool b_tree_search(const b_tree_t *tree, int key, uint64_t *value, int *nodes_read) {
    const node_t *node = tree->root;
    int read = 1, position = position_of(node, key);
    while (!has_key_at(node, position, key) && node->children != NULL) {
        node = node->children[position];
        position = position_of(node, key);
        read++;
    }
    bool found = has_key_at(node, position, key);
    if (found && value != NULL)
        *value = node->entries[position].value;
    if (nodes_read != NULL)
        *nodes_read = read;
    return found;
}

// Moves an entry from the sibling on the left to the parent, and the one of the parent to the child. The last
// child of the sibling comes along.
static void borrow_from_left(b_tree_t *tree, node_t *parent, int position) {
    node_t *child = parent->children[position], *sibling = parent->children[position - 1];
    open_entry(child, 0);
    child->entries[0] = parent->entries[position - 1];
    parent->entries[position - 1] = sibling->entries[sibling->count - 1];
    if (child->children != NULL) {
        open_child(child, 0);
        child->children[0] = sibling->children[sibling->count];
    }
    child->count++;
    sibling->count--;
    tree->stats.borrows++;
}

static void borrow_from_right(b_tree_t *tree, node_t *parent, int position) {
    node_t *child = parent->children[position], *sibling = parent->children[position + 1];
    child->entries[child->count] = parent->entries[position];
    parent->entries[position] = sibling->entries[0];
    close_entry(sibling, 0);
    if (child->children != NULL) {
        child->children[child->count + 1] = sibling->children[0];
        close_child(sibling, 0);
    }
    child->count++;
    sibling->count--;
    tree->stats.borrows++;
}

// Joins two children with the minimum of keys, and the entry between them, in the one on the left, which
// becomes full.
static void merge_children(b_tree_t *tree, node_t *parent, int position) {
    node_t *left = parent->children[position], *right = parent->children[position + 1];
    left->entries[left->count] = parent->entries[position];
    memcpy(left->entries + left->count + 1, right->entries, (size_t)right->count * sizeof(b_tree_entry_t));
    if (left->children != NULL)
        memcpy(left->children + left->count + 1, right->children,
               (size_t)(right->count + 1) * sizeof(node_t *));
    left->count += 1 + right->count;
    close_entry(parent, position);
    close_child(parent, position + 1);
    parent->count--;
    free_node(tree, right);
    tree->stats.merges++;
}

// Gives a child one key more than the minimum, so that the removal can go into it and take one out. Returns
// the child to go into, which is another one when the child was merged into its sibling on the left.
static node_t *prepare_child(b_tree_t *tree, node_t *parent, int position) {
    if (parent->children[position]->count > fewest_keys(tree))
        return parent->children[position];
    if (position > 0 && parent->children[position - 1]->count > fewest_keys(tree)) {
        borrow_from_left(tree, parent, position);
    } else if (position < parent->count && parent->children[position + 1]->count > fewest_keys(tree)) {
        borrow_from_right(tree, parent, position);
    } else {
        if (position == parent->count)
            position--;
        merge_children(tree, parent, position);
    }
    return parent->children[position];
}

// Takes the smallest or the largest entry out of a subtree whose root has more keys than the minimum.
static b_tree_entry_t remove_end(b_tree_t *tree, node_t *node, bool largest) {
    while (node->children != NULL)
        node = prepare_child(tree, node, largest ? node->count : 0);
    b_tree_entry_t entry = node->entries[largest ? node->count - 1 : 0];
    if (!largest)
        close_entry(node, 0);
    node->count--;
    return entry;
}

static bool remove_key(b_tree_t *tree, int key) {
    node_t *node = tree->root;
    for (;;) { // node has more keys than the minimum here, or is the root
        int position = position_of(node, key);
        if (!has_key_at(node, position, key)) {
            if (node->children == NULL)
                return false;
            node = prepare_child(tree, node, position);
        } else if (node->children == NULL) {
            close_entry(node, position);
            node->count--;
            return true;
        } else if (node->children[position]->count >
                   fewest_keys(tree)) { // the entry before it takes its place
            node->entries[position] = remove_end(tree, node->children[position], true);
            return true;
        } else if (node->children[position + 1]->count > fewest_keys(tree)) { // or the one after it
            node->entries[position] = remove_end(tree, node->children[position + 1], false);
            return true;
        } else { // or it goes down, to the middle of the two children merged
            merge_children(tree, node, position);
            node = node->children[position];
        }
    }
}

bool b_tree_remove(b_tree_t *tree, int key) {
    bool removed = remove_key(tree, key);
    if (removed)
        tree->stats.keys--;
    if (tree->root->count == 0 && tree->root->children != NULL) { // a merge took the last key of the root
        node_t *root = tree->root;
        tree->root = root->children[0];
        free_node(tree, root);
        tree->stats.levels--;
    }
    return removed;
}

b_tree_t *b_tree_create(int minimum_degree) {
    if (minimum_degree < 2 || minimum_degree > B_TREE_LARGEST_DEGREE)
        return NULL;
    b_tree_t *tree = malloc(sizeof *tree);
    if (tree == NULL)
        return NULL;
    *tree = (b_tree_t){minimum_degree, NULL, {0, 0, 1, 0, 0, 0}};
    tree->root = new_node(tree, true);
    if (tree->root == NULL) {
        free(tree);
        return NULL;
    }
    return tree;
}

static void free_nodes(node_t *node) {
    if (node->children != NULL)
        for (int i = 0; i <= node->count; i++)
            free_nodes(node->children[i]);
    free(node);
}

void b_tree_destroy(b_tree_t *tree) {
    if (tree == NULL)
        return;
    free_nodes(tree->root);
    free(tree);
}

static int visit_range(const node_t *node, int first, int last, void (*visit)(const b_tree_entry_t *, void *),
                       void *context) {
    int read = 1;
    for (int i = position_of(node, first); i <= node->count; i++) {
        // The child i has keys in the range unless the key before it, already visited, was the last one.
        if (node->children != NULL && (i == 0 || node->entries[i - 1].key < last))
            read += visit_range(node->children[i], first, last, visit, context);
        if (i == node->count || node->entries[i].key > last)
            break;
        visit(&node->entries[i], context);
    }
    return read;
}

int b_tree_range(const b_tree_t *tree, int first, int last,
                 void (*visit)(const b_tree_entry_t *entry, void *context), void *context) {
    return first > last ? 0 : visit_range(tree->root, first, last, visit, context);
}

typedef struct {
    const node_t *node;
    int level;
    int parent;
    int child;
} waiting_t;

bool b_tree_level_order(const b_tree_t *tree, void (*visit)(const b_tree_view_t *node, void *context),
                        void *context) {
    queue_t queue;
    waiting_t next = {tree->root, 0, -1, 0};
    queue_init(&queue, sizeof next, 0);
    bool ready = queue_enqueue(&queue, &next);
    for (int number = 0; ready && queue_dequeue(&queue, &next); number++) {
        const node_t *node = next.node;
        b_tree_view_t view = {node->entries, node->count, next.level, number, next.parent, next.child};
        visit(&view, context);
        for (int i = 0; node->children != NULL && i <= node->count && ready; i++) {
            waiting_t child = {node->children[i], next.level + 1, number, i};
            ready = queue_enqueue(&queue, &child);
        }
    }
    queue_free(&queue);
    return ready;
}

b_tree_stats_t b_tree_stats(const b_tree_t *tree) {
    return tree->stats;
}

typedef struct {
    const b_tree_t *tree;
    const int *previous; // the last key in order
    size_t keys, nodes;
} check_t;

// Checks a subtree in order. Returns what does not hold, or NULL.
static const char *check_nodes(const node_t *node, int level, check_t *check) {
    if (node->count > most_keys(check->tree))
        return "a node has too many keys";
    if (node->count < fewest_keys(check->tree) && node != check->tree->root)
        return "a node has too few keys";
    if (node->count == 0 && node->children != NULL)
        return "the root has one child";
    if ((node->children == NULL) != (level == check->tree->stats.levels))
        return "a leaf is not on the last level";
    check->nodes++;
    for (int i = 0; i <= node->count; i++) {
        const char *broken = node->children == NULL ? NULL : check_nodes(node->children[i], level + 1, check);
        if (broken != NULL)
            return broken;
        if (i == node->count)
            break;
        if (check->previous != NULL && *check->previous >= node->entries[i].key)
            return "the keys are not in order";
        check->previous = &node->entries[i].key;
        check->keys++;
    }
    return NULL;
}

const char *b_tree_check(const b_tree_t *tree) {
    check_t check = {tree, NULL, 0, 0};
    const char *broken = check_nodes(tree->root, 1, &check);
    if (broken == NULL && check.keys != tree->stats.keys)
        return "the count of keys is wrong";
    if (broken == NULL && check.nodes != tree->stats.nodes)
        return "the count of nodes is wrong";
    return broken;
}
