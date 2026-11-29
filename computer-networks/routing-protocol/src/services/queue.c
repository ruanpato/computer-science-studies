#include "../headers/queue.h"
#include "../headers/message.h"
#include <stdio.h>
#include <stdio_ext.h>
#include <stdlib.h>
#include <string.h>
#define QUEUE_MAX_LEN 100

// TODO use mutex to modify existing queue
// TODO use semaphore as queue elements counter

void destroy_queue(tp_struct_queue *queue) {
    tp_struct_queue_node *aux_node = NULL;
    tp_struct_queue_node *iterator_node = NULL;
    iterator_node = queue->most_left;
    while (iterator_node != NULL) {
        if (iterator_node->left == NULL && iterator_node->right == NULL) {
            // Queue with one element
            queue->most_left = NULL;
            queue->most_right = NULL;
        } else if (iterator_node->left == NULL) {
            // Remove most left element
            queue->most_left = iterator_node->right;
            iterator_node->right->left = NULL;
        } else if (iterator_node->right == NULL) {
            // Remove most right element
            queue->most_right = iterator_node->left;
            iterator_node->left->right = NULL;
        } else {
            // Remove an element in the middle of queue
            iterator_node->right->left = iterator_node->left;
            iterator_node->left->right = iterator_node->right;
        }
        aux_node = iterator_node;
        iterator_node = iterator_node->right;
        free(aux_node);
        queue->queue_size--;
    }
    free(queue);
}

tp_struct_queue *new_queue() {
    tp_struct_queue *new_queue = (tp_struct_queue *)malloc(sizeof(tp_struct_queue));
    if (new_queue == NULL) {
        printf("new_queue == NULL");
    }
    new_queue->most_left = NULL;
    new_queue->most_right = NULL;
    new_queue->queue_size = 0;
    return new_queue;
}

/**
 * Remove the most right element;
 */
void pop_queue(tp_struct_queue *queue) {
    if (queue->most_right == NULL) {
        printf("Empty queue.\n");
        return;
    }
    tp_struct_queue_node *aux_node = queue->most_right;
    // List with one element
    if (aux_node->left == NULL) {
        queue->most_left = NULL;
        queue->most_right = NULL;
        queue->queue_size--;
        free(aux_node);
        return;
    }
    // List with more than one element
    queue->most_right = aux_node->left;
    queue->most_right->right = NULL;
    queue->queue_size--;
    free(aux_node);
    return;
}

/**
 * Add new element to left;
 */
void push_queue(tp_struct_queue *queue, tp_message message) {
    tp_struct_queue_node *new_node = (tp_struct_queue_node *)malloc(sizeof(tp_struct_queue_node));
    new_node->message = message;
    // first element
    if (queue->most_left == NULL && queue->most_right == NULL) {
        new_node->left = NULL;
        new_node->right = NULL;
        queue->most_left = new_node;
        queue->most_right = new_node;
        queue->queue_size++;
        return;
    }
    // Add to left
    new_node->right = queue->most_left;
    new_node->left = NULL;
    queue->most_left->left = new_node;
    queue->most_left = new_node;
    queue->queue_size++;
    return;
}
