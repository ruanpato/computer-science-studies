// A set of whole numbers in a red-black tree, changed by commands. It says how many rotations and changes of
// colour each key cost, checks the rules of the tree after each one and draws it. Type help for the commands.
#include "../common/console.h"
#include "../common/tree_drawing.h"
#include "red_black_tree.h"
#include <stdio.h>
#include <string.h>

#define MAXIMUM_DRAWN 31

static const char *const help = "  insert NUMBER...  add numbers\n"
                                "  remove NUMBER...  take numbers out\n"
                                "  find NUMBER       say whether a number is in the set\n"
                                "  order             the numbers in ascending order\n"
                                "  levels            the nodes, level by level\n"
                                "  show              draw the tree\n"
                                "  dot               the tree as a Graphviz graph\n"
                                "  clear             start again\n"
                                "  help              this text\n"
                                "  quit              leave\n";

static const char *plural(unsigned long count) {
    return count == 1 ? "" : "s";
}

static void write_label(char *label, const red_black_view_t *node) {
    snprintf(label, LABEL_SIZE, node->red ? "(%d)" : "%d", node->key);
}

static void add_to_drawing(const red_black_view_t *node, void *context) {
    drawn_node_t *nodes = context;
    write_label(nodes[node->number].label, node);
    nodes[node->number].color = node->red ? RED : NO_COLOR_AT_ALL;
    nodes[node->number].left = nodes[node->number].right = NO_CHILD;
    if (node->parent >= 0 && node->right)
        nodes[node->parent].right = node->number;
    else if (node->parent >= 0)
        nodes[node->parent].left = node->number;
}

static void draw(const red_black_tree_t *tree) {
    drawn_node_t nodes[MAXIMUM_DRAWN];
    if (tree->count == 0) {
        printf("The tree is empty.\n");
        return;
    }
    if (tree->count > MAXIMUM_DRAWN) {
        printf("The tree has %zu numbers and height %d; it is drawn with up to %d.\n", tree->count,
               red_black_height(tree), MAXIMUM_DRAWN);
        return;
    }
    printf("\n");
    if (!red_black_level_order(tree, add_to_drawing, nodes) || !draw_tree(nodes, (int)tree->count, 4))
        printf("There is no memory to draw the tree.\n");
    printf("\n");
}

static void print_in_level(const red_black_view_t *node, void *context) {
    int *level = context;
    char label[LABEL_SIZE];
    write_label(label, node);
    if (node->level != *level)
        printf("%s  level %d:", node->level == 0 ? "" : "\n", node->level);
    printf(" %s%s%s", color_on(node->red ? RED : NO_COLOR_AT_ALL), label, color_off());
    *level = node->level;
}

static void print_levels(const red_black_tree_t *tree) {
    int level = -1;
    if (tree->count == 0)
        printf("The tree is empty.");
    else if (!red_black_level_order(tree, print_in_level, &level))
        printf("\nThere is no memory to go on.");
    printf("\n");
}

static void print_dot_node(const red_black_view_t *node, void *context) {
    (void)context;
    printf("  n%d [label=\"%d\", fillcolor=%s];\n", node->number, node->key, node->red ? "red3" : "black");
    if (node->parent >= 0)
        printf("  n%d:%s -> n%d;\n", node->parent, node->right ? "se" : "sw", node->number);
}

static void print_dot(const red_black_tree_t *tree) {
    printf("digraph red_black_tree {\n  node [shape=circle, style=filled, fontcolor=white];\n");
    if (!red_black_level_order(tree, print_dot_node, NULL))
        printf("  // There is no memory to go on.\n");
    printf("}\n");
}

static void print_key(int key, void *context) {
    bool *first = context;
    printf("%s%d", *first ? "" : " ", key);
    *first = false;
}

static void print_order(const red_black_tree_t *tree) {
    bool first = true;
    if (tree->count == 0)
        printf("The tree is empty.");
    red_black_in_order(tree, print_key, &first);
    printf("\n");
}

// Adds or removes each number of the rest of the line, and draws the tree after the last one.
static void change(red_black_tree_t *tree, bool insert, char *rest) {
    int key;
    if (*rest == '\0') {
        printf("Type one or more whole numbers, as in: %s 5 3 8\n", insert ? "insert" : "remove");
        return;
    }
    while (*rest != '\0') {
        const char *word = next_word(&rest);
        unsigned long rotations = tree->rotations, recolours = tree->recolours;
        if (!parse_int(word, &key)) {
            printf("%s is not a whole number that fits in the tree.\n", word);
            continue;
        }
        if (insert) {
            red_black_result_t result = red_black_insert(tree, key);
            if (result != RED_BLACK_INSERTED) {
                printf(result == RED_BLACK_ALREADY_THERE ? "%d is already there.\n"
                                                         : "There is no memory for %d.\n",
                       key);
                continue;
            }
        } else if (!red_black_remove(tree, key)) {
            printf("%d is not there.\n", key);
            continue;
        }
        rotations = tree->rotations - rotations;
        recolours = tree->recolours - recolours;
        printf("%s %d: %lu rotation%s, %lu change%s of colour.\n", insert ? "Inserted" : "Removed", key,
               rotations, plural(rotations), recolours, plural(recolours));
        const char *broken = red_black_check(tree);
        if (broken != NULL)
            printf("This is no longer a red-black tree: %s.\n", broken);
    }
    draw(tree);
}

// Runs one command. Returns false when it is the one that ends the program.
static bool run(char *line, red_black_tree_t *tree) {
    char *rest = line;
    const char *command = next_word(&rest);
    int key;
    if (*command == '\0')
        return true;
    if (strcmp(command, "quit") == 0)
        return false;
    if (strcmp(command, "help") == 0)
        printf("%s", help);
    else if (strcmp(command, "insert") == 0 || strcmp(command, "remove") == 0)
        change(tree, command[0] == 'i', rest);
    else if (strcmp(command, "find") == 0 && parse_int(next_word(&rest), &key) && *rest == '\0')
        printf("%d is %s.\n", key, red_black_contains(tree, key) ? "there" : "not there");
    else if (strcmp(command, "find") == 0)
        printf("Type one whole number, as in: find 5\n");
    else if (strcmp(command, "order") == 0)
        print_order(tree);
    else if (strcmp(command, "levels") == 0)
        print_levels(tree);
    else if (strcmp(command, "show") == 0)
        draw(tree);
    else if (strcmp(command, "dot") == 0)
        print_dot(tree);
    else if (strcmp(command, "clear") == 0)
        red_black_free(tree);
    else
        printf("There is no command %s. Type help to see them.\n", command);
    return true;
}

int main(int argc, char **argv) {
    red_black_tree_t tree;
    char line[400];
    if (!console_start(argc, argv))
        return 2;
    red_black_init(&tree);
    printf("A set of whole numbers in a red-black tree. Red nodes are in parentheses. Type help for the "
           "commands.\n");
    while (read_command(line, sizeof line) && run(line, &tree))
        ;
    red_black_free(&tree);
    return 0;
}
