#include "../headers/queue.h"
#include "../headers/custom_string.h"
#include "../headers/message.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// The clock of the waits: one that never goes back, where a condition variable can use it
#ifdef __APPLE__
#define WAIT_CLOCK CLOCK_REALTIME
#else
#define WAIT_CLOCK CLOCK_MONOTONIC
#endif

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
        destroy_message(&aux_node->message);
        free(aux_node);
        queue->queue_size--;
    }
    pthread_cond_destroy(&queue->not_empty);
    pthread_mutex_destroy(&queue->lock);
    free(queue);
}

tp_struct_queue *new_queue(void) {
    tp_struct_queue *new_queue = allocate_more(NULL, sizeof(tp_struct_queue));
    new_queue->most_left = NULL;
    new_queue->most_right = NULL;
    new_queue->queue_size = 0;
    pthread_mutex_init(&new_queue->lock, NULL);
    pthread_condattr_t attributes;
    pthread_condattr_init(&attributes);
#ifndef __APPLE__
    pthread_condattr_setclock(&attributes, WAIT_CLOCK);
#endif
    pthread_cond_init(&new_queue->not_empty, &attributes);
    pthread_condattr_destroy(&attributes);
    return new_queue;
}

/**
 * Remove the most right element, with the queue locked and not empty;
 */
static tp_message remove_most_right(tp_struct_queue *queue) {
    tp_struct_queue_node *aux_node = queue->most_right;
    tp_message message = aux_node->message;
    queue->most_right = aux_node->left;
    if (queue->most_right == NULL) {
        // List with one element
        queue->most_left = NULL;
    } else {
        // List with more than one element
        queue->most_right->right = NULL;
    }
    queue->queue_size--;
    free(aux_node);
    return message;
}

/**
 * Remove the most right element;
 */
void pop_queue(tp_struct_queue *queue) {
    tp_message message;
    if (take_queue(queue, &message, 0))
        destroy_message(&message);
    else
        printf("Empty queue.\n");
}

/**
 * Wait for an element and take the most right one;
 */
bool take_queue(tp_struct_queue *queue, tp_message *message, int timeout_ms) {
    struct timespec limit;
    clock_gettime(WAIT_CLOCK, &limit);
    limit.tv_sec += timeout_ms / 1000;
    limit.tv_nsec += (long)(timeout_ms % 1000) * 1000000;
    if (limit.tv_nsec >= 1000000000) {
        limit.tv_sec++;
        limit.tv_nsec -= 1000000000;
    }
    pthread_mutex_lock(&queue->lock);
    // A wait may end without a push, so the queue is looked at again after each one
    while (queue->most_right == NULL && timeout_ms > 0 &&
           pthread_cond_timedwait(&queue->not_empty, &queue->lock, &limit) != ETIMEDOUT) {
    }
    bool found = queue->most_right != NULL;
    if (found)
        *message = remove_most_right(queue);
    pthread_mutex_unlock(&queue->lock);
    return found;
}

/**
 * Add new element to left;
 */
bool push_queue(tp_struct_queue *queue, tp_message message) {
    pthread_mutex_lock(&queue->lock);
    if (queue->queue_size == QUEUE_MAX_LEN) {
        pthread_mutex_unlock(&queue->lock);
        destroy_message(&message);
        return false;
    }
    tp_struct_queue_node *new_node = allocate_more(NULL, sizeof(tp_struct_queue_node));
    new_node->message = message;
    new_node->left = NULL;
    new_node->right = queue->most_left;
    if (queue->most_left == NULL) {
        // first element
        queue->most_right = new_node;
    } else {
        // Add to left
        queue->most_left->left = new_node;
    }
    queue->most_left = new_node;
    queue->queue_size++;
    pthread_cond_signal(&queue->not_empty);
    pthread_mutex_unlock(&queue->lock);
    return true;
}
