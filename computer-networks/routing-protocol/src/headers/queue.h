#ifndef QUEUE_H
#define QUEUE_H

#include "message.h"

typedef struct struct_queue_node {
    struct struct_queue_node *left;
    struct struct_queue_node *right;
    tp_message message; // Maybe use queue in all structs, and set this as a union
} tp_struct_queue_node;

typedef struct struct_queue {
    int queue_size;
    tp_struct_queue_node *most_left;
    tp_struct_queue_node *most_right;
} tp_struct_queue;

void destroy_queue(tp_struct_queue *queue);
tp_struct_queue *new_queue();
void pop_queue(tp_struct_queue *queue);
void push_queue(tp_struct_queue *queue, tp_message message);

#endif
