#include "red_black_tree.h"
#include "../queue-and-deque/queue.h"
#include <stdlib.h>

// The two children are in an array, so that each case of a repair and its mirror are the same code: what one
// does with side, the other does with the other side, !side.
enum { LEFT, RIGHT };

struct red_black_node {
    int key;
    bool red;
    red_black_node_t *parent;
    red_black_node_t *child[2];
};

static bool is_red(const red_black_node_t *node) {
    return node != NULL && node->red;
}

static void paint(red_black_tree_t *tree, red_black_node_t *node, bool red) {
    if (node->red != red)
        tree->recolours++;
    node->red = red;
}

// Puts node in the place of old, below the parent of old.
static void replace(red_black_tree_t *tree, const red_black_node_t *old, red_black_node_t *node) {
    red_black_node_t *parent = old->parent;
    if (parent == NULL)
        tree->root = node;
    else
        parent->child[parent->child[RIGHT] == old] = node;
    if (node != NULL)
        node->parent = parent;
}

// Rotates a node down to a side: its child on the other side takes its place, and the subtree between the two
// changes hands. The keys stay in order.
static void rotate(red_black_tree_t *tree, red_black_node_t *node, int side) {
    red_black_node_t *up = node->child[!side], *between = up->child[side];
    replace(tree, node, up);
    up->child[side] = node;
    node->parent = up;
    node->child[!side] = between;
    if (between != NULL)
        between->parent = node;
    tree->rotations++;
}

// After an insertion, the only rule that can be broken is that a red node, the new one, has a red parent.
static void repair_insertion(red_black_tree_t *tree, red_black_node_t *node) {
    while (is_red(node->parent)) {
        red_black_node_t *parent = node->parent, *grandparent = parent->parent; // black, since parent is red
        int side = grandparent->child[RIGHT] == parent;
        red_black_node_t *uncle = grandparent->child[!side];
        if (is_red(
                uncle)) { // case 1: the black of the grandparent comes down to both, and the problem goes up
            paint(tree, parent, false);
            paint(tree, uncle, false);
            paint(tree, grandparent, true);
            node = grandparent;
            continue;
        }
        if (parent->child[!side] == node) { // case 2: the node is on the inner side; take it to the outer one
            rotate(tree, parent, side);
            parent = node;
        }
        paint(tree, parent, false); // case 3: the parent takes the place and the colour of the grandparent
        paint(tree, grandparent, true);
        rotate(tree, grandparent, !side);
        return;
    }
    paint(tree, tree->root, false);
}

red_black_result_t red_black_insert(red_black_tree_t *tree, int key) {
    red_black_node_t *parent = NULL;
    for (red_black_node_t *node = tree->root; node != NULL; node = node->child[key > node->key]) {
        if (node->key == key)
            return RED_BLACK_ALREADY_THERE;
        parent = node;
    }
    red_black_node_t *node = malloc(sizeof *node);
    if (node == NULL)
        return RED_BLACK_NO_MEMORY;
    *node = (red_black_node_t){key, true, parent, {NULL, NULL}};
    if (parent == NULL)
        tree->root = node;
    else
        parent->child[key > parent->key] = node;
    tree->count++;
    repair_insertion(tree, node);
    return RED_BLACK_INSERTED;
}

// After the removal of a black node, the paths through node, which took its place and can be an empty
// subtree, have one black node less than the others. The parent comes apart, since an empty subtree does not
// know it.
static void repair_removal(red_black_tree_t *tree, red_black_node_t *node, red_black_node_t *parent) {
    while (parent != NULL && !is_red(node)) {
        int side = parent->child[RIGHT] == node;
        red_black_node_t *sibling = parent->child[!side]; // never empty: its paths have more black nodes
        if (is_red(sibling)) { // case 1: rotate it up, which gives the node a black sibling
            paint(tree, sibling, false);
            paint(tree, parent, true);
            rotate(tree, parent, side);
            sibling = parent->child[!side];
        }
        if (!is_red(sibling->child[LEFT]) && !is_red(sibling->child[RIGHT])) {
            paint(tree, sibling,
                  true); // case 2: take one black from the sibling too, and go up with the problem
            node = parent;
            parent = node->parent;
            continue;
        }
        if (!is_red(sibling->child[!side])) { // case 3: the red child of the sibling is the inner one; make
                                              // it outer
            paint(tree, sibling->child[side], false);
            paint(tree, sibling, true);
            rotate(tree, sibling, !side);
            sibling = parent->child[!side];
        }
        paint(tree, sibling, parent->red); // case 4: the parent comes down as the black that was missing
        paint(tree, parent, false);
        paint(tree, sibling->child[!side], false);
        rotate(tree, parent, side);
        return;
    }
    if (node != NULL) // a red node, or the root, gives the black that was missing by becoming black
        paint(tree, node, false);
}

bool red_black_remove(red_black_tree_t *tree, int key) {
    red_black_node_t *node = tree->root;
    while (node != NULL && node->key != key)
        node = node->child[key > node->key];
    if (node == NULL)
        return false;
    if (node->child[LEFT] != NULL && node->child[RIGHT] != NULL) {
        // The next key takes the place of this one, and its old node, which has no left child, goes instead.
        red_black_node_t *next = node->child[RIGHT];
        while (next->child[LEFT] != NULL)
            next = next->child[LEFT];
        node->key = next->key;
        node = next;
    }
    red_black_node_t *child = node->child[node->child[LEFT] == NULL], *parent = node->parent;
    bool black = !node->red;
    replace(tree, node, child);
    free(node);
    tree->count--;
    if (black)
        repair_removal(tree, child, parent);
    return true;
}

bool red_black_contains(const red_black_tree_t *tree, int key) {
    const red_black_node_t *node = tree->root;
    while (node != NULL && node->key != key)
        node = node->child[key > node->key];
    return node != NULL;
}

void red_black_init(red_black_tree_t *tree) {
    *tree = (red_black_tree_t){NULL, 0, 0, 0};
}

static void free_nodes(red_black_node_t *node) {
    if (node == NULL)
        return;
    free_nodes(node->child[LEFT]);
    free_nodes(node->child[RIGHT]);
    free(node);
}

void red_black_free(red_black_tree_t *tree) {
    free_nodes(tree->root);
    red_black_init(tree);
}

static int height_of(const red_black_node_t *node) {
    if (node == NULL)
        return -1;
    int left = height_of(node->child[LEFT]), right = height_of(node->child[RIGHT]);
    return 1 + (left > right ? left : right);
}

int red_black_height(const red_black_tree_t *tree) {
    return height_of(tree->root);
}

static void visit_in_order(const red_black_node_t *node, void (*visit)(int key, void *context),
                           void *context) {
    if (node == NULL)
        return;
    visit_in_order(node->child[LEFT], visit, context);
    visit(node->key, context);
    visit_in_order(node->child[RIGHT], visit, context);
}

void red_black_in_order(const red_black_tree_t *tree, void (*visit)(int key, void *context), void *context) {
    visit_in_order(tree->root, visit, context);
}

typedef struct {
    const red_black_node_t *node;
    int level;
    int parent;
} waiting_t;

bool red_black_level_order(const red_black_tree_t *tree,
                           void (*visit)(const red_black_view_t *node, void *context), void *context) {
    queue_t queue;
    waiting_t next = {tree->root, 0, -1};
    queue_init(&queue, sizeof next, 0);
    bool ready = tree->root == NULL || queue_enqueue(&queue, &next);
    for (int number = 0; ready && queue_dequeue(&queue, &next); number++) {
        const red_black_node_t *node = next.node, *parent = node->parent;
        red_black_view_t view = {node->key, node->red,   next.level,
                                 number,    next.parent, parent != NULL && parent->child[RIGHT] == node};
        visit(&view, context);
        for (int side = LEFT; side <= RIGHT && ready; side++) {
            waiting_t child = {node->child[side], next.level + 1, number};
            ready = child.node == NULL || queue_enqueue(&queue, &child);
        }
    }
    queue_free(&queue);
    return ready;
}

typedef struct {
    const char *broken; // the first rule that does not hold, or NULL
    const int *previous;
    size_t count;
} check_t;

// Checks a subtree in order. Returns the number of black nodes on each path down to an empty subtree.
static int check_nodes(const red_black_node_t *node, const red_black_node_t *parent, check_t *check) {
    if (node == NULL || check->broken != NULL)
        return 0;
    if (node->parent != parent) {
        check->broken = "a node does not point to its parent";
        return 0;
    }
    int left = check_nodes(node->child[LEFT], node, check);
    if (check->broken == NULL) {
        if (check->previous != NULL && *check->previous >= node->key)
            check->broken = "the keys are not in order";
        else if (node->red && (is_red(node->child[LEFT]) || is_red(node->child[RIGHT])))
            check->broken = "a red node has a red child";
    }
    check->previous = &node->key;
    check->count++;
    int right = check_nodes(node->child[RIGHT], node, check);
    if (check->broken == NULL && left != right)
        check->broken = "two paths from a node have different numbers of black nodes";
    return left + !node->red;
}

const char *red_black_check(const red_black_tree_t *tree) {
    check_t check = {NULL, NULL, 0};
    if (is_red(tree->root))
        return "the root is red";
    check_nodes(tree->root, NULL, &check);
    if (check.broken == NULL && check.count != tree->count)
        return "the count is not the number of nodes";
    return check.broken;
}
