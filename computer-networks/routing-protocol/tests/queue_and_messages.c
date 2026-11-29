/* Creates messages, pushes them to a queue and pops one, printing the queue after each step. */
#include "../src/headers/custom_string.h"
#include "../src/headers/message.h"
#include "../src/headers/queue.h"
#include <stdio.h>
#include <string.h>

int main() {
    char test2[] = "test";
    print_test(test2);
    tp_message message = new_message("payload content", "dest_id", "orig_id", "control");
    printf("%s\n", to_string_message(message));
    tp_struct_queue *queue = new_queue();
    printf("Queue created: %d\n", queue->queue_size);
    push_queue(queue, new_message("payload content", "dest_id", "orig_id", "control"));
    printf("%d:\n%s\n", queue->queue_size, to_string_message(queue->most_right->message));
    push_queue(queue, new_message("payload content2", "dest_id2", "orig_id2", "control2"));
    printf("%d\nmost_left:\n%s\nmost_right:\n%s\n", queue->queue_size,
           to_string_message(queue->most_left->message), to_string_message(queue->most_right->message));
    pop_queue(queue);
    printf("%d\nmost_left:\n%s\nmost_right:\n%s\n", queue->queue_size,
           to_string_message(queue->most_left->message), to_string_message(queue->most_right->message));
    push_queue(queue, new_message("Lorem Ipsum", "0001", "0002", "message"));
    printf("%d\nmost_left:\n%s\nmost_right:\n%s\n", queue->queue_size,
           to_string_message(queue->most_left->message), to_string_message(queue->most_right->message));
    push_queue(queue, new_message("Ipsum Lorem", "0002", "0001", "control"));
    printf("%d\nmost_left:\n%s\nmost_right:\n%s\n", queue->queue_size,
           to_string_message(queue->most_left->message), to_string_message(queue->most_right->message));
    destroy_queue(queue);
}
