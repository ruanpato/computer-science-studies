// Unit tests of the red-black tree. The random ones check the rules of the tree after every operation and
// compare its keys with those of a sorted array.
#include "../../tests/check.h"
#include "../../tests/check_malloc.h"
#include "../../tests/random.h"
#include "../red_black_tree.c" // and not only its header, to break trees on purpose and see the check notice
#include <limits.h>
#include <string.h>

#define MODEL_SIZE 400
#define OPERATIONS 10000

typedef struct {
    int keys[MODEL_SIZE];
    int count;
} keys_t;

static void collect(int key, void *context) {
    keys_t *keys = context;
    if (keys->count < MODEL_SIZE)
        keys->keys[keys->count] = key;
    keys->count++;
}

static bool has_keys(const red_black_tree_t *tree, const int *keys, int count) {
    keys_t found = {{0}, 0};
    red_black_in_order(tree, collect, &found);
    return found.count == count && tree->count == (size_t)count &&
           memcmp(found.keys, keys, (size_t)count * sizeof *keys) == 0;
}

typedef struct {
    char text[500];
} text_t;

static void write_node(const red_black_view_t *node, void *context) {
    char *end = strchr(((text_t *)context)->text, '\0');
    sprintf(end, "%d:%d%s<%d%s ", node->level, node->key, node->red ? "r" : "b", node->parent,
            node->parent < 0 ? ""
            : node->right    ? "R"
                             : "L");
}

// The whole tree as text: level:key, r for red or b for black, and the number and the side of the parent.
static bool looks_like(const red_black_tree_t *tree, const char *expected) {
    text_t text = {""};
    bool same = red_black_level_order(tree, write_node, &text) && strcmp(text.text, expected) == 0;
    if (!same)
        printf("expected %s\nbut got  %s\n", expected, text.text);
    return same;
}

static void insert_all(red_black_tree_t *tree, const int *keys, int count) {
    for (int i = 0; i < count; i++) {
        CHECK(red_black_insert(tree, keys[i]) == RED_BLACK_INSERTED);
        CHECK(red_black_check(tree) == NULL);
    }
}

// An empty tree has nothing to find, to remove or to visit, and still works after it was emptied.
static void test_empty(void) {
    red_black_tree_t tree;
    red_black_init(&tree);
    CHECK(!red_black_contains(&tree, 1) && !red_black_remove(&tree, 1) && red_black_height(&tree) == -1);
    CHECK(looks_like(&tree, "") && has_keys(&tree, (int[]){0}, 0) && red_black_check(&tree) == NULL);
    CHECK(red_black_insert(&tree, 1) == RED_BLACK_INSERTED && looks_like(&tree, "0:1b<-1 "));
    CHECK(red_black_insert(&tree, 1) == RED_BLACK_ALREADY_THERE && tree.count == 1 &&
          red_black_height(&tree) == 0);
    CHECK(red_black_remove(&tree, 1) && tree.root == NULL && red_black_check(&tree) == NULL);
    CHECK(red_black_insert(&tree, INT_MIN) == RED_BLACK_INSERTED &&
          red_black_insert(&tree, INT_MAX) == RED_BLACK_INSERTED);
    CHECK(has_keys(&tree, (int[]){INT_MIN, INT_MAX}, 2) && red_black_contains(&tree, INT_MIN));
    red_black_free(&tree);
    CHECK(tree.root == NULL && tree.count == 0);
}

// The outer case takes one rotation, and the inner one two. Both give the same tree.
static void test_insertion_rotations(void) {
    const int orders[4][3] = {{1, 2, 3}, {3, 2, 1}, {1, 3, 2}, {3, 1, 2}};
    for (int i = 0; i < 4; i++) {
        red_black_tree_t tree;
        red_black_init(&tree);
        insert_all(&tree, orders[i], 3);
        CHECK(looks_like(&tree, "0:2b<-1 1:1r<0L 1:3r<0R ") && tree.rotations == (i < 2 ? 1u : 2u));
        red_black_free(&tree);
    }
}

// A red uncle is solved with colours alone: the fourth key rotates nothing.
static void test_insertion_recolouring(void) {
    red_black_tree_t tree;
    red_black_init(&tree);
    insert_all(&tree, (int[]){2, 1, 3}, 3);
    CHECK(tree.rotations == 0);
    insert_all(&tree, (int[]){4}, 1);
    CHECK(looks_like(&tree, "0:2b<-1 1:1b<0L 1:3b<0R 2:4r<2R ") && tree.rotations == 0);
    red_black_free(&tree);
}

// Each case of the repair after a removal, on the smallest trees that have it, and its mirror.
static void test_removal_cases(void) {
    static const struct {
        int keys[8], count, removed;
        unsigned rotations; // of the last removal
        const char *after;
    } cases[] = {
        {{2, 1, 3, 4}, 4, 4, 0, "0:2b<-1 1:1b<0L 1:3b<0R "}, // a red leaf: nothing to repair
        {{2, 1, 3, 4}, 4, 3, 0, "0:2b<-1 1:1b<0L 1:4b<0R "}, // its red child becomes black
        {{2, 1, 3, 4}, 4, 1, 1, "0:3b<-1 1:2b<0L 1:4b<0R "}, // case 4: the outer nephew is red
        {{3, 4, 2, 1}, 4, 4, 1, "0:2b<-1 1:1b<0L 1:3b<0R "}, // and its mirror
        {{2, 1, 4, 3}, 4, 1, 2, "0:3b<-1 1:2b<0L 1:4b<0R "}, // case 3: the inner one is
        {{3, 4, 1, 2}, 4, 4, 2, "0:2b<-1 1:1b<0L 1:3b<0R "}, // and its mirror
        {{1, 2, 3, 4, 5, 6},
         6,
         1,
         1,
         "0:4b<-1 1:2b<0L 1:5b<0R 2:3r<1R 2:6r<2R "}, // case 1, then 2: a red sibling
        {{6, 5, 4, 3, 2, 1}, 6, 6, 1, "0:3b<-1 1:2b<0L 1:5b<0R 2:1r<1L 2:4r<2L "}, // and its mirror
        {{2, 1, 3, 4}, 4, 2, 0, "0:3b<-1 1:1b<0L 1:4b<0R "}, // two children: the next key moves in
    };
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        red_black_tree_t tree;
        red_black_init(&tree);
        insert_all(&tree, cases[i].keys, cases[i].count);
        unsigned long before = tree.rotations;
        CHECK(red_black_remove(&tree, cases[i].removed) && red_black_check(&tree) == NULL);
        CHECK(looks_like(&tree, cases[i].after));
        CHECK(tree.rotations - before == cases[i].rotations);
        red_black_free(&tree);
    }
    // Case 2 up to the root: three black nodes, and the one that is removed takes a level with it.
    red_black_tree_t tree;
    red_black_init(&tree);
    insert_all(&tree, (int[]){2, 1, 3, 4}, 4);
    CHECK(red_black_remove(&tree, 4) && red_black_remove(&tree, 1) && looks_like(&tree, "0:2b<-1 1:3r<0R "));
    red_black_free(&tree);
}

// When there is no memory, the tree keeps what it had, and the visit in level order says that it stopped.
static void test_no_memory(void) {
    red_black_tree_t tree;
    text_t text = {""};
    red_black_init(&tree);
    allocations_left = 3;
    insert_all(&tree, (int[]){2, 1, 3}, 3);
    CHECK(red_black_insert(&tree, 4) == RED_BLACK_NO_MEMORY &&
          red_black_insert(&tree, 3) == RED_BLACK_ALREADY_THERE);
    CHECK(red_black_check(&tree) == NULL && has_keys(&tree, (int[]){1, 2, 3}, 3));
    CHECK(!red_black_level_order(&tree, write_node, &text));
    allocations_left = -1;
    red_black_free(&tree);
}

static bool check_says(const red_black_tree_t *tree, const char *expected) {
    const char *broken = red_black_check(tree);
    return expected == NULL ? broken == NULL : broken != NULL && strcmp(broken, expected) == 0;
}

// The check finds each rule that a tree can break. The tree is 2 over 1 and 3, all black, with a red 4
// under 3.
static void test_check(void) {
    red_black_tree_t tree;
    red_black_init(&tree);
    insert_all(&tree, (int[]){2, 1, 3, 4}, 4);
    red_black_node_t *root = tree.root, *one = root->child[LEFT], *three = root->child[RIGHT];
    root->red = true;
    CHECK(check_says(&tree, "the root is red"));
    root->red = false;
    three->red = true;
    CHECK(check_says(&tree, "a red node has a red child"));
    three->red = false;
    one->red = true;
    CHECK(check_says(&tree, "two paths from a node have different numbers of black nodes"));
    one->red = false;
    one->key = 2;
    CHECK(check_says(&tree, "the keys are not in order"));
    one->key = 1;
    three->child[RIGHT]->key = 0;
    CHECK(check_says(&tree, "the keys are not in order"));
    three->child[RIGHT]->key = 4;
    three->parent = one;
    CHECK(check_says(&tree, "a node does not point to its parent"));
    three->parent = root;
    tree.count++;
    CHECK(check_says(&tree, "the count is not the number of nodes"));
    tree.count--;
    CHECK(check_says(&tree, NULL));
    red_black_free(&tree);
}

// The same operations on the tree and on a sorted array, with the rules checked after every one.
static void test_random(uint32_t seed, int range) {
    random_t random = {seed};
    keys_t model = {{0}, 0};
    red_black_tree_t tree;
    const char *broken = NULL;
    bool same = true;
    red_black_init(&tree);
    for (int i = 0; i < OPERATIONS && same && broken == NULL; i++) {
        int key = random_below(&random, range) - range / 2, position = 0;
        bool insert = random_below(&random, 100) < (i / 1000 % 2 == 0 ? 70 : 30);
        unsigned long rotations = tree.rotations;
        while (position < model.count && model.keys[position] < key)
            position++;
        bool there = position < model.count && model.keys[position] == key;
        int *place = model.keys + position;
        same = red_black_contains(&tree, key) == there;
        if (insert) {
            same = same &&
                   red_black_insert(&tree, key) == (there ? RED_BLACK_ALREADY_THERE : RED_BLACK_INSERTED);
            if (!there) {
                memmove(place + 1, place, (size_t)(model.count++ - position) * sizeof(int));
                *place = key;
            }
        } else {
            same = same && red_black_remove(&tree, key) == there;
            if (there)
                memmove(place, place + 1, (size_t)(--model.count - position) * sizeof(int));
        }
        same = same && has_keys(&tree, model.keys, model.count) &&
               tree.rotations - rotations <= (insert ? 2u : 3u);
        broken = red_black_check(&tree);
    }
    CHECK(same);
    CHECK(broken == NULL);
    if (broken != NULL)
        printf("seed %u: %s\n", (unsigned)seed, broken);
    red_black_free(&tree);
}

// The height stays below 2 log2(n + 1), in the orders that make a plain search tree a list.
static void test_height(void) {
    enum { COUNT = 4095 }; // log2(COUNT + 1) is 12
    for (int order = 0; order < 2; order++) {
        red_black_tree_t tree;
        red_black_init(&tree);
        for (int i = 0; i < COUNT; i++)
            CHECK(red_black_insert(&tree, order == 0 ? i : COUNT - i) == RED_BLACK_INSERTED);
        CHECK(red_black_check(&tree) == NULL && red_black_height(&tree) <= 24);
        red_black_free(&tree);
    }
}

int main(void) {
    test_empty();
    test_insertion_rotations();
    test_insertion_recolouring();
    test_removal_cases();
    test_check();
    test_no_memory();
    for (uint32_t seed = 1; seed <= 4; seed++)
        test_random(seed, seed % 2 == 0 ? 60 : MODEL_SIZE);
    test_height();
    return report("red-black tree");
}
