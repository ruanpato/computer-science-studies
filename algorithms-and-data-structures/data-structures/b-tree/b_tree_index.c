// An index of a table on a B-tree, changed by commands. Each new key gets the next row of an imaginary table,
// and the index finds the row of a key. It says what each operation did to the nodes, checks the rules of the
// tree and prints it level by level. Type help for the commands.
#include "../common/console.h"
#include "b_tree.h"
#include <inttypes.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>

#define LARGEST_DEGREE 1000
#define MAXIMUM_SHOWN 100

static const char *const help =
    "  insert KEY...   add keys, each one with the next row of the table\n"
    "  remove KEY...   take keys out\n"
    "  find KEY        the row of a key, and how many nodes were read to find it\n"
    "  range FROM TO   the keys from FROM to TO, with their rows\n"
    "  order           every key in ascending order\n"
    "  show            the nodes, level by level\n"
    "  stats           the size of the tree and what happened to its nodes\n"
    "  dot             the tree as a Graphviz graph\n"
    "  degree T        start again with minimum degree T: from T - 1 to 2T - 1 keys in a node\n"
    "  help            this text\n"
    "  quit            leave\n";

typedef struct {
    b_tree_t *tree;
    int degree;
    uint64_t next_row;
} index_t;

static const char *plural(unsigned long count) {
    return count == 1 ? "" : "s";
}

typedef struct {
    int level, parent;
} place_t;

static void show_node(const b_tree_view_t *node, void *context) {
    place_t *last = context;
    if (node->level != last->level)
        printf("%s  level %d: ", node->level == 0 ? "" : "\n", node->level);
    else
        printf(node->parent != last->parent ? "  %s/%s  " : " ", color_on(GREY), color_off());
    printf("%s[%s", color_on(CYAN), color_off());
    for (int i = 0; i < node->count; i++)
        printf("%s%d", i == 0 ? "" : " ", node->entries[i].key);
    printf("%s]%s", color_on(CYAN), color_off());
    *last = (place_t){node->level, node->parent};
}

// Prints each level on a line, with the children of the same node side by side and a bar between the others.
static void show(const b_tree_t *tree) {
    b_tree_stats_t stats = b_tree_stats(tree);
    place_t last = {-1, -1};
    if (stats.keys > MAXIMUM_SHOWN) {
        printf("The tree has %zu keys in %d levels; it is shown with up to %d.\n", stats.keys, stats.levels,
               MAXIMUM_SHOWN);
        return;
    }
    if (!b_tree_level_order(tree, show_node, &last))
        printf("\nThere is no memory to go on.");
    printf("\n");
}

static void print_dot_node(const b_tree_view_t *node, void *context) {
    (void)context;
    printf("  n%d [label=\"<c0>", node->number);
    for (int i = 0; i < node->count; i++)
        printf("|%d|<c%d>", node->entries[i].key, i + 1);
    printf("\"];\n");
    if (node->parent >= 0)
        printf("  n%d:c%d -> n%d;\n", node->parent, node->child, node->number);
}

static void print_dot(const b_tree_t *tree) {
    printf("digraph b_tree {\n  node [shape=record, height=0.3];\n");
    if (!b_tree_level_order(tree, print_dot_node, NULL))
        printf("  // There is no memory to go on.\n");
    printf("}\n");
}

static void print_key(const b_tree_entry_t *entry, void *context) {
    bool *first = context;
    printf("%s%d", *first ? "" : " ", entry->key);
    *first = false;
}

static void print_row(const b_tree_entry_t *entry, void *context) {
    int *count = context;
    printf("  %11d  row %" PRIu64 "\n", entry->key, entry->value);
    (*count)++;
}

static void print_stats(const index_t *index) {
    b_tree_stats_t stats = b_tree_stats(index->tree);
    printf("Minimum degree %d: from %d to %d keys in each node but the root.\n", index->degree,
           index->degree - 1, 2 * index->degree - 1);
    printf("%zu key%s in %zu node%s on %d level%s.\n", stats.keys, plural(stats.keys), stats.nodes,
           plural(stats.nodes), stats.levels, plural((unsigned long)stats.levels));
    printf("%lu split%s, %lu key%s from siblings and %lu merge%s until now.\n", stats.splits,
           plural(stats.splits), stats.borrows, plural(stats.borrows), stats.merges, plural(stats.merges));
}

static void find(const index_t *index, char *rest) {
    int key, read;
    uint64_t row;
    if (!parse_int(next_word(&rest), &key) || *rest != '\0') {
        printf("Type one whole number, as in: find 42\n");
        return;
    }
    if (b_tree_search(index->tree, key, &row, &read))
        printf("%d is in row %" PRIu64 ": %d node%s read.\n", key, row, read, plural((unsigned long)read));
    else
        printf("%d is not there: %d node%s read.\n", key, read, plural((unsigned long)read));
}

static void print_range(const index_t *index, char *rest) {
    int first, last, count = 0;
    if (!parse_int(next_word(&rest), &first) || !parse_int(next_word(&rest), &last) || *rest != '\0') {
        printf("Type two whole numbers, as in: range 10 20\n");
        return;
    }
    int read = b_tree_range(index->tree, first, last, print_row, &count);
    printf("%d key%s: %d node%s read.\n", count, plural((unsigned long)count), read,
           plural((unsigned long)read));
}

static void print_order(const index_t *index) {
    bool first = true;
    if (b_tree_stats(index->tree).keys == 0)
        printf("The tree is empty.");
    b_tree_range(index->tree, INT_MIN, INT_MAX, print_key, &first);
    printf("\n");
}

// Says what an operation did to the nodes, from the numbers before it.
static void print_changes(const char *done, int key, b_tree_stats_t before, b_tree_stats_t after) {
    unsigned long splits = after.splits - before.splits, borrows = after.borrows - before.borrows,
                  merges = after.merges - before.merges;
    printf("%s %d", done, key);
    if (splits > 0)
        printf(", %lu split%s", splits, plural(splits));
    if (borrows > 0)
        printf(", %lu key%s from a sibling", borrows, plural(borrows));
    if (merges > 0)
        printf(", %lu merge%s", merges, plural(merges));
    if (after.levels != before.levels)
        printf(", now with %d level%s", after.levels, plural((unsigned long)after.levels));
    printf(".\n");
}

// Adds or removes each key of the rest of the line, and shows the tree after the last one.
static void change(index_t *index, bool insert, char *rest) {
    int key;
    if (*rest == '\0') {
        printf("Type one or more whole numbers, as in: %s 5 3 8\n", insert ? "insert" : "remove");
        return;
    }
    while (*rest != '\0') {
        const char *word = next_word(&rest);
        b_tree_stats_t before = b_tree_stats(index->tree);
        if (!parse_int(word, &key)) {
            printf("%s is not a whole number that fits in the tree.\n", word);
            continue;
        }
        if (insert) {
            b_tree_result_t result = b_tree_insert(index->tree, key, index->next_row);
            if (result != B_TREE_INSERTED) {
                printf(result == B_TREE_ALREADY_THERE ? "%d is already there.\n"
                                                      : "There is no memory for %d.\n",
                       key);
                continue;
            }
            index->next_row++;
        } else if (!b_tree_remove(index->tree, key)) {
            printf("%d is not there.\n", key);
            continue;
        }
        print_changes(insert ? "Inserted" : "Removed", key, before, b_tree_stats(index->tree));
        const char *broken = b_tree_check(index->tree);
        if (broken != NULL)
            printf("This is no longer a B-tree: %s.\n", broken);
    }
    show(index->tree);
}

static void change_degree(index_t *index, char *rest) {
    int degree;
    if (!parse_int(next_word(&rest), &degree) || *rest != '\0' || degree < 2 || degree > LARGEST_DEGREE) {
        printf("Type a minimum degree from 2 to %d, as in: degree 3\n", LARGEST_DEGREE);
        return;
    }
    b_tree_t *tree = b_tree_create(degree);
    if (tree == NULL) {
        printf("There is no memory for a new tree.\n");
        return;
    }
    b_tree_destroy(index->tree);
    *index = (index_t){tree, degree, 1};
    printf("An empty tree with minimum degree %d: up to %d keys in a node.\n", degree, 2 * degree - 1);
}

// Runs one command. Returns false when it is the one that ends the program.
static bool run(char *line, index_t *index) {
    char *rest = line;
    const char *command = next_word(&rest);
    if (*command == '\0')
        return true;
    if (strcmp(command, "quit") == 0)
        return false;
    if (strcmp(command, "help") == 0)
        printf("%s", help);
    else if (strcmp(command, "insert") == 0 || strcmp(command, "remove") == 0)
        change(index, command[0] == 'i', rest);
    else if (strcmp(command, "find") == 0)
        find(index, rest);
    else if (strcmp(command, "range") == 0)
        print_range(index, rest);
    else if (strcmp(command, "order") == 0)
        print_order(index);
    else if (strcmp(command, "show") == 0)
        show(index->tree);
    else if (strcmp(command, "stats") == 0)
        print_stats(index);
    else if (strcmp(command, "dot") == 0)
        print_dot(index->tree);
    else if (strcmp(command, "degree") == 0)
        change_degree(index, rest);
    else
        printf("There is no command %s. Type help to see them.\n", command);
    return true;
}

int main(int argc, char **argv) {
    char line[400];
    if (!console_start(argc, argv))
        return 2;
    index_t index = {b_tree_create(2), 2, 1};
    if (index.tree == NULL) {
        fprintf(stderr, "There is no memory for the tree.\n");
        return 1;
    }
    printf("An index on a B-tree, with up to 3 keys in a node. Type help for the commands.\n");
    while (read_command(line, sizeof line) && run(line, &index))
        ;
    b_tree_destroy(index.tree);
    return 0;
}
