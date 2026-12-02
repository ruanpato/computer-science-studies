#ifndef QUEUE_H
#define QUEUE_H

#include "message.h"
#include <pthread.h>
#include <stdbool.h>

#define QUEUE_MAX_LEN 100

typedef struct struct_queue_node {
    struct struct_queue_node *left;
    struct struct_queue_node *right;
    tp_message message;
} tp_struct_queue_node;

// The threads that receive push messages, and the one that routes takes them. Every function locks the queue.
typedef struct struct_queue {
    int queue_size;
    tp_struct_queue_node *most_left;
    tp_struct_queue_node *most_right;
    pthread_mutex_t lock;
    pthread_cond_t not_empty;
} tp_struct_queue;

tp_struct_queue *new_queue(void);
// Free the queue and the messages that are still in it
void destroy_queue(tp_struct_queue *queue);

// Add a message, whose strings then belong to the queue. Returns false, and frees the message, if the queue
// already has QUEUE_MAX_LEN of them.
bool push_queue(tp_struct_queue *queue, tp_message message);
// Remove the oldest message and free it
void pop_queue(tp_struct_queue *queue);
// Remove the oldest message and hand it over, after waiting at most timeout_ms for one to come.
// Returns false if none came.
bool take_queue(tp_struct_queue *queue, tp_message *message, int timeout_ms);

#endif
