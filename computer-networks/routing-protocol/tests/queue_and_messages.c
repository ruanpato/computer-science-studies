/* Creates messages, pushes them to a queue and pops one, printing the queue after each step. */
#include "../src/headers/custom_string.h"
#include "../src/headers/message.h"
#include "../src/headers/queue.h"
#include <stdio.h>
#include <stdlib.h>

static void show_message(tp_message message) {
    char *text = to_string_message(message);
    printf("%s\n", text);
    free(text);
}

static void show_queue(const tp_struct_queue *queue) {
    printf("%d\nmost_left:\n", queue->queue_size);
    show_message(queue->most_left->message);
    printf("most_right:\n");
    show_message(queue->most_right->message);
}

int main() {
    char test2[] = "test";
    print_test(test2);
    tp_message message = new_message("payload content", "dest_id", "orig_id", "control");
    show_message(message);
    destroy_message(&message);
    tp_struct_queue *queue = new_queue();
    printf("Queue created: %d\n", queue->queue_size);
    push_queue(queue, new_message("payload content", "dest_id", "orig_id", "control"));
    printf("%d:\n", queue->queue_size);
    show_message(queue->most_right->message);
    push_queue(queue, new_message("payload content2", "dest_id2", "orig_id2", "control2"));
    show_queue(queue);
    pop_queue(queue);
    show_queue(queue);
    push_queue(queue, new_message("Lorem Ipsum", "0001", "0002", "message"));
    show_queue(queue);
    push_queue(queue, new_message("Ipsum Lorem", "0002", "0001", "control"));
    show_queue(queue);
    destroy_queue(queue);
}
