// Puts the same keys in the AVL tree of ../avl-tree/avl_tree.c, in the red-black tree and in two B-trees,
// then removes half of them, and compares the heights and the rotations. The keys come from a fixed seed, so
// the tables are always the same.
//
// The AVL tree is the program as it is. This file is built with -finstrument-functions, which makes every
// function call
// __cyg_profile_func_enter() first, and that is where its rotations are counted.
#include "../b-tree/b_tree.h"
#include "../tests/random.h"
#include "red_black_tree.h"
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define main avl_tree_main
#include "../avl-tree/avl_tree.c"
#undef main

#define SEED 78
#define SMALL_DEGREE 2
#define LARGE_DEGREE 64

static unsigned long avl_rotations;

__attribute__((no_instrument_function)) void __cyg_profile_func_enter(void *function, void *caller);
__attribute__((no_instrument_function)) void __cyg_profile_func_exit(void *function, void *caller);

void __cyg_profile_func_enter(void *function, void *caller) {
    (void)caller;
    if ((uintptr_t)function == (uintptr_t)rotate_left || (uintptr_t)function == (uintptr_t)rotate_right)
        avl_rotations++;
}

void __cyg_profile_func_exit(void *function, void *caller) {
    (void)function;
    (void)caller;
}

typedef enum { ASCENDING, ZIGZAG, RANDOM } order_t;

enum { ORDERS = 3, SIZES = 3 };

static const char *const order_names[ORDERS] = {"ascending", "zigzag", "random"};
static const int sizes[SIZES] = {1000, 8000, 64000};

static void shuffle(int *keys, int n, random_t *random) {
    for (int i = n - 1; i > 0; i--) {
        int other = random_below(random, i + 1), key = keys[i];
        keys[i] = keys[other];
        keys[other] = key;
    }
}

// The keys from 1 to n: in ascending order, from both ends to the middle, or at random.
static void fill(int *keys, int n, order_t order, random_t *random) {
    for (int i = 0; i < n; i++)
        keys[i] = order == ZIGZAG ? (i % 2 == 0 ? i / 2 + 1 : n - i / 2) : i + 1;
    if (order == RANDOM)
        shuffle(keys, n, random);
}

typedef struct {
    node_t *avl;
    red_black_tree_t red_black;
    b_tree_t *small, *large;
} trees_t;

// Whether an AVL tree is one: its keys are in order, from above *previous on, the height kept in each node is
// the real one, and no node has a balance factor outside -1 to 1.
static bool avl_is_right(node_t *node, int *previous) {
    if (node == NULL)
        return true;
    if (!avl_is_right(node->left, previous) || node->info <= *previous)
        return false;
    *previous = node->info;
    return avl_is_right(node->right, previous) && node->bf == height(node) && abs(balance_factor(node)) <= 1;
}

// A row of a table. The heights are in edges, also those of the B-trees.
typedef struct {
    int n, avl, red_black, small, large;
    double avl_rotations, red_black_rotations; // per operation
} row_t;

// The field bf of avl_tree.c is the height of the node.
static row_t measure(int n, const trees_t *trees, unsigned long red_black_rotations, int operations) {
    return (row_t){n,
                   trees->avl->bf,
                   red_black_height(&trees->red_black),
                   b_tree_stats(trees->small).levels - 1,
                   b_tree_stats(trees->large).levels - 1,
                   (double)avl_rotations / operations,
                   (double)red_black_rotations / operations};
}

static bool insert_keys(trees_t *trees, const int *keys, int n) {
    avl_rotations = 0;
    for (int i = 0; i < n; i++) {
        trees->avl = insert(trees->avl, keys[i]);
        if (red_black_insert(&trees->red_black, keys[i]) != RED_BLACK_INSERTED ||
            b_tree_insert(trees->small, keys[i], 0) != B_TREE_INSERTED ||
            b_tree_insert(trees->large, keys[i], 0) != B_TREE_INSERTED)
            return false;
    }
    return true;
}

static bool remove_keys(trees_t *trees, const int *keys, int n) {
    avl_rotations = 0;
    for (int i = 0; i < n; i++) {
        trees->avl = remove_value(trees->avl, keys[i]);
        if (!red_black_remove(&trees->red_black, keys[i]) || !b_tree_remove(trees->small, keys[i]) ||
            !b_tree_remove(trees->large, keys[i]))
            return false;
    }
    return true;
}

static bool are_right(const trees_t *trees) {
    int previous = 0; // the keys start from 1
    return avl_is_right(trees->avl, &previous) && red_black_check(&trees->red_black) == NULL &&
           b_tree_check(trees->small) == NULL && b_tree_check(trees->large) == NULL;
}

// Fills the rows of one order and one size: after inserting n keys, and after removing half of them, at
// random for the random order and the first ones that came in for the others. Returns false, after a message,
// when it could not.
static bool compare(order_t order, int n, row_t *inserted, row_t *removed) {
    random_t random = {SEED};
    trees_t trees = {NULL, {NULL, 0, 0, 0}, b_tree_create(SMALL_DEGREE), b_tree_create(LARGE_DEGREE)};
    int *keys = malloc((size_t)n * sizeof *keys);
    bool right = keys != NULL && trees.small != NULL && trees.large != NULL;
    if (right) {
        fill(keys, n, order, &random);
        right = insert_keys(&trees, keys, n) && are_right(&trees);
    }
    if (right) {
        unsigned long rotations = trees.red_black.rotations;
        *inserted = measure(n, &trees, rotations, n);
        if (order == RANDOM)
            shuffle(keys, n, &random);
        right = remove_keys(&trees, keys, n / 2) && are_right(&trees);
        *removed = measure(n - n / 2, &trees, trees.red_black.rotations - rotations, n / 2);
    }
    if (!right)
        fprintf(stderr, "A tree of %d keys could not be built, or is not right.\n", n);
    while (trees.avl != NULL)
        trees.avl = remove_value(trees.avl, trees.avl->info);
    red_black_free(&trees.red_black);
    b_tree_destroy(trees.small);
    b_tree_destroy(trees.large);
    free(keys);
    return right;
}

static void print_table(const char *title, const char *operation, row_t rows[ORDERS][SIZES]) {
    printf("%s\n\n", title);
    printf("                           height, in edges                      rotations per %s\n", operation);
    printf("order            n  log2 n     AVL red-black  B, t = %d B, t = %d       AVL red-black\n",
           SMALL_DEGREE, LARGE_DEGREE);
    for (int order = 0; order < ORDERS; order++) {
        for (int i = 0; i < SIZES; i++) {
            const row_t *row = &rows[order][i];
            printf("%-10s %7d %7.1f %7d %9d %9d %9d %9.3f %9.3f\n", order_names[order], row->n, log2(row->n),
                   row->avl, row->red_black, row->small, row->large, row->avl_rotations,
                   row->red_black_rotations);
        }
    }
}

int main(void) {
    static row_t inserted[ORDERS][SIZES], removed[ORDERS][SIZES];
    for (int order = 0; order < ORDERS; order++)
        for (int i = 0; i < SIZES; i++)
            if (!compare((order_t)order, sizes[i], &inserted[order][i], &removed[order][i]))
                return 1;
    print_table("After inserting n keys", "insertion", inserted);
    printf("\n");
    print_table("After removing half of the keys", "removal", removed);
    return 0;
}
