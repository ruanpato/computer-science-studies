#include "tree_drawing.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    const drawn_node_t *nodes;
    int *in_order; // the nodes, in in-order
    int *column;   // of each node
    int *depth;    // of each node
    int placed;
    int deepest;
} drawing_t;

static void place(drawing_t *drawing, int node, int depth) {
    if (node == NO_CHILD)
        return;
    place(drawing, drawing->nodes[node].left, depth + 1);
    drawing->column[node] = drawing->placed;
    drawing->in_order[drawing->placed++] = node;
    drawing->depth[node] = depth;
    if (depth > drawing->deepest)
        drawing->deepest = depth;
    place(drawing, drawing->nodes[node].right, depth + 1);
}

// Writes spaces, or another character, from the column *at up to the column target.
static void fill(int *at, int target, char c) {
    for (; *at < target; (*at)++)
        putchar(c);
}

static void draw_labels(const drawing_t *drawing, int depth) {
    int at = 0;
    for (int i = 0; i < drawing->placed; i++) {
        int node = drawing->in_order[i];
        if (drawing->depth[node] != depth)
            continue;
        const char *label = drawing->nodes[node].label;
        int length = (int)strlen(label);
        fill(&at, drawing->column[node] - (length - 1) / 2, ' ');
        printf("%s%s%s", color_on(drawing->nodes[node].color), label, color_off());
        at += length;
    }
    putchar('\n');
}

// Draws the branches between the nodes of a level and their children.
static void draw_branches(const drawing_t *drawing, int depth) {
    int at = 0;
    for (int i = 0; i < drawing->placed; i++) {
        int node = drawing->in_order[i], left = drawing->nodes[node].left, right = drawing->nodes[node].right;
        if (drawing->depth[node] != depth || (left == NO_CHILD && right == NO_CHILD))
            continue;
        int middle = drawing->column[node];
        int start = left == NO_CHILD ? middle : drawing->column[left];
        int end = right == NO_CHILD ? middle : drawing->column[right];
        fill(&at, start, ' ');
        fill(&at, start + 1, '+');
        fill(&at, middle, '-');
        fill(&at, middle + 1, '+');
        fill(&at, end, '-');
        fill(&at, end + 1, '+');
    }
    putchar('\n');
}

bool draw_tree(const drawn_node_t *nodes, int count, int margin) {
    if (count == 0)
        return true;
    int *memory = malloc(3 * (size_t)count * sizeof *memory);
    if (memory == NULL)
        return false;
    drawing_t drawing = {nodes, memory, memory + count, memory + 2 * count, 0, 0};
    place(&drawing, 0, 0);

    int longest = 1;
    for (int i = 0; i < count; i++)
        if ((int)strlen(nodes[i].label) > longest)
            longest = (int)strlen(nodes[i].label);
    // Nodes of the same level are at least two places apart, which have to hold a label and a space. A place
    // has at least two columns, for the branches to show.
    int place_width = longest / 2 + 1 > 2 ? longest / 2 + 1 : 2;
    for (int i = 0; i < count; i++)
        drawing.column[i] = margin + (longest - 1) / 2 + drawing.column[i] * place_width;

    for (int depth = 0; depth <= drawing.deepest; depth++) {
        draw_labels(&drawing, depth);
        if (depth < drawing.deepest)
            draw_branches(&drawing, depth);
    }
    free(memory);
    return true;
}
