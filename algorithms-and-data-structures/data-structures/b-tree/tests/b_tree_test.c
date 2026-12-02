// Unit tests of the B-tree. The random ones check the rules of the tree after every operation and compare its
// entries with those of a sorted array, for several minimum degrees.
#include "../../tests/check.h"
#include "../../tests/check_malloc.h"
#include "../../tests/random.h"
#include "../b_tree.c" // and not only its header, to break trees on purpose and see the check notice
#include <limits.h>
#include <string.h>

#define MODEL_SIZE 400
#define OPERATIONS 10000

typedef struct {
    b_tree_entry_t entries[MODEL_SIZE];
    int count;
} model_t;

static void collect(const b_tree_entry_t *entry, void *context) {
    model_t *model = context;
    if (model->count < MODEL_SIZE)
        model->entries[model->count] = *entry;
    model->count++;
}

// Whether the keys from first to last, with their values, are the same in the tree and in the sorted array.
static bool same_range(const b_tree_t *tree, const model_t *model, int first, int last) {
    static model_t found;
    int position = 0;
    found.count = 0;
    b_tree_range(tree, first, last, collect, &found);
    for (int i = 0; i < model->count; i++) {
        const b_tree_entry_t *entry = &model->entries[i];
        if (entry->key < first || entry->key > last)
            continue;
        if (position >= found.count || found.entries[position].key != entry->key ||
            found.entries[position].value != entry->value)
            return false;
        position++;
    }
    return position == found.count;
}

typedef struct {
    char text[500];
    int level, parent;
} text_t;

static void write_node(const b_tree_view_t *node, void *context) {
    text_t *text = context;
    char *end = strchr(text->text, '\0');
    if (node->number > 0)
        end += sprintf(end, "%s",
                       node->level != text->level     ? " | "
                       : node->parent != text->parent ? " / "
                                                      : " ");
    for (int i = 0; i < node->count; i++)
        end += sprintf(end, "%s%d", i == 0 ? "" : ",", node->entries[i].key);
    text->level = node->level;
    text->parent = node->parent;
}

// The whole tree as text: commas between keys, a space between siblings, / between cousins and | between
// levels.
static bool looks_like(const b_tree_t *tree, const char *expected) {
    text_t text = {"", 0, -1};
    bool same = b_tree_level_order(tree, write_node, &text) && strcmp(text.text, expected) == 0;
    if (!same)
        printf("expected %s\nbut got  %s\n", expected, text.text);
    return same && b_tree_check(tree) == NULL;
}

static b_tree_t *tree_up_to(int degree, int last) {
    b_tree_t *tree = b_tree_create(degree);
    CHECK(tree != NULL);
    for (int key = 1; key <= last; key++)
        CHECK(b_tree_insert(tree, key, (uint64_t)key * 10) == B_TREE_INSERTED && b_tree_check(tree) == NULL);
    return tree;
}

// An empty tree is a leaf without keys. The minimum degree has to be from 2 to the largest one.
static void test_empty(void) {
    CHECK(b_tree_create(1) == NULL && b_tree_create(-5) == NULL &&
          b_tree_create(B_TREE_LARGEST_DEGREE + 1) == NULL);
    b_tree_t *tree = b_tree_create(2);
    model_t none = {.count = 0};
    int read;
    CHECK(looks_like(tree, "") && same_range(tree, &none, INT_MIN, INT_MAX) &&
          b_tree_stats(tree).levels == 1);
    CHECK(!b_tree_search(tree, 5, NULL, &read) && read == 1 && !b_tree_remove(tree, 5));
    uint64_t value = 0;
    CHECK(b_tree_insert(tree, INT_MAX, UINT64_MAX) == B_TREE_INSERTED &&
          b_tree_insert(tree, INT_MIN, 3) == B_TREE_INSERTED);
    CHECK(b_tree_search(tree, INT_MAX, &value, NULL) && value == UINT64_MAX);
    CHECK(b_tree_remove(tree, INT_MAX) && b_tree_remove(tree, INT_MIN) && looks_like(tree, ""));
    b_tree_destroy(tree);
    b_tree_destroy(NULL);
}

// A key that is already there keeps its value, also when the insertion splits the node that has it in the
// middle.
static void test_same_key(void) {
    b_tree_t *tree = tree_up_to(2, 3);
    uint64_t value;
    CHECK(looks_like(tree, "1,2,3"));
    CHECK(b_tree_insert(tree, 2, 99) == B_TREE_ALREADY_THERE && looks_like(tree, "2 | 1 3"));
    CHECK(b_tree_search(tree, 2, &value, NULL) && value == 20 && b_tree_stats(tree).keys == 3);
    b_tree_destroy(tree);
    tree = tree_up_to(2, 5);
    CHECK(looks_like(tree, "2 | 1 3,4,5") && b_tree_insert(tree, 4, 99) == B_TREE_ALREADY_THERE);
    CHECK(looks_like(tree, "2,4 | 1 3 5") && b_tree_search(tree, 4, &value, NULL) && value == 40);
    b_tree_destroy(tree);
}

// A full node splits before a key goes into it, and the tree grows at the root.
static void test_split(void) {
    b_tree_t *tree = tree_up_to(2, 10);
    CHECK(looks_like(tree, "4 | 2 6,8 | 1 3 / 5 7 9,10"));
    b_tree_stats_t stats = b_tree_stats(tree);
    CHECK(stats.keys == 10 && stats.nodes == 8 && stats.levels == 3 && stats.splits == 5 &&
          stats.merges == 0);
    b_tree_destroy(tree);
    tree = tree_up_to(3, 6);
    CHECK(looks_like(tree, "3 | 1,2 4,5,6"));
    b_tree_destroy(tree);
}

// Each case of a removal, with how many keys came from siblings and how many nodes were merged.
static void test_removal_cases(void) {
    static const struct {
        int last, removed[4];
        unsigned long borrows, merges;
        const char *after;
    } cases[] = {
        {5, {5}, 0, 0, "2 | 1 3,4"},                 // from a leaf with keys to spare
        {5, {1}, 1, 0, "3 | 2 4,5"},                 // the leaf gets a key from the sibling on the right
        {5, {4, 5, 2}, 0, 1, "1,3"},                 // both children have the minimum: the key goes down
        {5, {2}, 0, 0, "3 | 1 4,5"},                 // the next key takes the place of the one in the root
        {10, {4}, 0, 1, "5 | 2 8 | 1 3 / 6,7 9,10"}, // the same, after a merge on the way down to it
        {4, {4, 3}, 0, 1, "1,2"},                    // a merge at the root takes a level from the tree
        {4, {99}, 0, 0, "2 | 1 3,4"},                // a key that is not there
    };
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        b_tree_t *tree = tree_up_to(2, cases[i].last);
        for (int j = 0; j < 4 && cases[i].removed[j] != 0; j++) {
            int key = cases[i].removed[j];
            CHECK(b_tree_remove(tree, key) == (key <= cases[i].last) && b_tree_check(tree) == NULL);
            CHECK(!b_tree_search(tree, key, NULL, NULL));
        }
        CHECK(looks_like(tree, cases[i].after));
        CHECK(b_tree_stats(tree).borrows == cases[i].borrows && b_tree_stats(tree).merges == cases[i].merges);
        b_tree_destroy(tree);
    }
}

static bool check_says(const b_tree_t *tree, const char *expected) {
    const char *broken = b_tree_check(tree);
    return expected == NULL ? broken == NULL : broken != NULL && strcmp(broken, expected) == 0;
}

// The check finds each rule that a tree can break. The tree is 2 over 1 and 3,4,5.
static void test_check(void) {
    b_tree_t *tree = tree_up_to(2, 5);
    node_t *root = tree->root, *left = root->children[0], *right = root->children[1];
    right->count = 4;
    CHECK(check_says(tree, "a node has too many keys"));
    right->count = 3;
    left->count = 0;
    CHECK(check_says(tree, "a node has too few keys"));
    left->count = 1;
    root->count = 0;
    CHECK(check_says(tree, "the root has one child"));
    root->count = 1;
    left->entries[0].key = 2;
    CHECK(check_says(tree, "the keys are not in order"));
    left->entries[0].key = 1;
    right->entries[2].key = 4;
    CHECK(check_says(tree, "the keys are not in order"));
    right->entries[2].key = 5;
    tree->stats.levels++;
    CHECK(check_says(tree, "a leaf is not on the last level"));
    tree->stats.levels--;
    tree->stats.keys++;
    CHECK(check_says(tree, "the count of keys is wrong"));
    tree->stats.keys--;
    tree->stats.nodes++;
    CHECK(check_says(tree, "the count of nodes is wrong"));
    tree->stats.nodes--;
    CHECK(check_says(tree, NULL));
    b_tree_destroy(tree);
}

// A range reads the nodes that can have its keys, and no others.
static void test_range(void) {
    b_tree_t *tree = tree_up_to(2, 10); // 4 | 2 6,8 | 1 3 / 5 7 9,10
    model_t found = {.count = 0};
    CHECK(b_tree_range(tree, 7, 9, collect, &found) == 4 && found.count == 3 && found.entries[0].value == 70);
    CHECK(b_tree_range(tree, INT_MIN, INT_MAX, collect, &found) == 8 && found.count == 13);
    CHECK(b_tree_range(tree, 9, 7, collect, &found) == 0 && b_tree_range(tree, 11, 20, collect, &found) == 3);
    CHECK(found.count == 13);
    CHECK(b_tree_range(tree, 7, 8, collect, &found) == 3 &&
          found.count == 15); // it stops at the 8, above 9 and 10
    b_tree_destroy(tree);
}

// When there is no memory, for the node of a split or for the new root, the tree keeps the keys it had.
static void test_no_memory(void) {
    for (int allocations = 0; allocations < 2; allocations++) {
        allocations_left = allocations;
        CHECK(b_tree_create(2) == NULL);
    }
    allocations_left = -1;
    b_tree_t *tree = tree_up_to(2, 3);
    for (int allocations = 0; allocations < 2; allocations++) {
        allocations_left = allocations;
        CHECK(b_tree_insert(tree, 4, 40) == B_TREE_NO_MEMORY);
        allocations_left = -1;
        CHECK(looks_like(tree, "1,2,3") && b_tree_stats(tree).nodes == 1);
    }
    b_tree_destroy(tree);
    tree = tree_up_to(2, 5);
    allocations_left = 0;
    CHECK(b_tree_insert(tree, 6, 60) == B_TREE_NO_MEMORY);
    allocations_left = -1;
    CHECK(looks_like(tree, "2 | 1 3,4,5"));
    b_tree_destroy(tree);
}

// The fewest nodes that the rules allow to be read: a search in a tree of height h has at least 2 t^h - 1
// keys.
static void test_levels(void) {
    b_tree_t *tree = tree_up_to(50, 5000);
    int read;
    CHECK(b_tree_stats(tree).levels == 2 || b_tree_stats(tree).levels == 3);
    CHECK(b_tree_search(tree, 4999, NULL, &read) && read <= b_tree_stats(tree).levels);
    for (int key = 1; key <= 5000; key++)
        CHECK(b_tree_remove(tree, key));
    CHECK(looks_like(tree, "") && b_tree_stats(tree).nodes == 1 && b_tree_stats(tree).levels == 1);
    b_tree_destroy(tree);
}

// The same operations on the tree and on a sorted array, with the rules checked after every one.
static void test_random(uint32_t seed, int degree, int range) {
    random_t random = {seed};
    static model_t model;
    const char *broken = NULL;
    bool same = true;
    b_tree_t *tree = b_tree_create(degree);
    model.count = 0;
    for (int i = 0; i < OPERATIONS && same && broken == NULL; i++) {
        int key = random_below(&random, range) - range / 2, position = 0, read;
        uint64_t value = random_next(&random), found = 0;
        while (position < model.count && model.entries[position].key < key)
            position++;
        b_tree_entry_t *place = model.entries + position;
        bool there = position < model.count && place->key == key;
        same = b_tree_search(tree, key, &found, &read) == there && (!there || found == place->value) &&
               read <= b_tree_stats(tree).levels;
        if (random_below(&random, 100) < (i / 1000 % 2 == 0 ? 70 : 30)) {
            same =
                same && b_tree_insert(tree, key, value) == (there ? B_TREE_ALREADY_THERE : B_TREE_INSERTED);
            if (!there) {
                memmove(place + 1, place, (size_t)(model.count++ - position) * sizeof *place);
                *place = (b_tree_entry_t){key, value};
            }
        } else {
            same = same && b_tree_remove(tree, key) == there;
            if (there)
                memmove(place, place + 1, (size_t)(--model.count - position) * sizeof *place);
        }
        int first = random_below(&random, range) - range / 2, last = random_below(&random, range) - range / 2;
        same = same && same_range(tree, &model, INT_MIN, INT_MAX) && same_range(tree, &model, first, last);
        broken = b_tree_check(tree);
    }
    CHECK(same);
    CHECK(broken == NULL);
    if (broken != NULL)
        printf("seed %u, degree %d: %s\n", (unsigned)seed, degree, broken);
    b_tree_destroy(tree);
}

int main(void) {
    test_empty();
    test_same_key();
    test_split();
    test_removal_cases();
    test_check();
    test_range();
    test_no_memory();
    test_levels();
    for (int degree = 2; degree <= 5; degree++)
        test_random((uint32_t)degree, degree, degree % 2 == 0 ? MODEL_SIZE : 60);
    test_random(9, 16, MODEL_SIZE);
    return report("B-tree");
}
