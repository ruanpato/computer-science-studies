// Draws a binary tree in the terminal, from the root down, with every node above its subtrees:
//
//           1
//       +---+---+
//       3       2
//     +-+-+
//     7   4
//
// The column of a node is its place in the in-order traversal. Two nodes next to each other in that order are
// on different levels, since one is above the other, so labels on the same level never touch.
#ifndef TREE_DRAWING_H
#define TREE_DRAWING_H

#include "console.h"

#define LABEL_SIZE 16
#define NO_CHILD (-1)

// A node to draw: what to write, in which colour, and the positions of its children in the array of nodes.
typedef struct {
    char label[LABEL_SIZE];
    color_t color;
    int left, right;
} drawn_node_t;

// Draws the count nodes of the array, with the root at position 0, each line after margin spaces. Returns
// false when there is no memory for the drawing.
bool draw_tree(const drawn_node_t *nodes, int count, int margin);

#endif
