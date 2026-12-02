/* Writes and reads messages. With an argument, it is a filter for tests/messages_and_json.py: it reads JSON
   messages separated by zero bytes and answers each one with the message that it understood, or with
   "refused". */
#include "../src/headers/custom_string.h"
#include "../src/headers/message.h"
#include "../src/headers/queue.h"
#include "check.h"
#include <stdlib.h>
#include <string.h>

static bool same(const tp_message *a, const tp_message *b) {
    return strcmp(a->header.destination_router_id, b->header.destination_router_id) == 0 &&
           strcmp(a->header.origin_router_id, b->header.origin_router_id) == 0 &&
           strcmp(a->header.type, b->header.type) == 0 && a->header.time_to_live == b->header.time_to_live &&
           strcmp(a->payload.payload_data, b->payload.payload_data) == 0;
}

static void test_there_and_back(void) {
    static const char *const payloads[] = {"",
                                           "pastel de vento",
                                           "\"quotes\" and \\backslashes\\",
                                           "a\nb\tc\x01\x7f",
                                           "água de coco, 5 \xe2\x82\xac",
                                           "} , \"payload\": \"another\""};
    for (size_t i = 0; i < sizeof payloads / sizeof payloads[0]; i++) {
        tp_message message = new_message(payloads[i], "6", "1", TYPE_MESSAGE_DATA);
        message.header.time_to_live = (int)i;
        char *text = to_string_message(message);
        tp_message read;
        CHECK(parse_message(text, &read));
        CHECK(same(&message, &read));
        free(text);
        destroy_message(&read);
        destroy_message(&message);
    }
    FINISH("a message comes back from JSON as it went, whatever its payload has");
}

static void test_every_cut(void) {
    tp_message message = new_message("the \"vector\" \\ of 2", "1", "2", TYPE_MESSAGE_CONTROL);
    char *text = to_string_message(message);
    size_t last = strrchr(text, '}') - text;
    for (size_t length = 0; length <= last; length++) {
        char *cut = copy_string(text);
        cut[length] = '\0';
        tp_message read;
        CHECK(!parse_message(cut, &read));
        free(cut);
    }
    free(text);
    destroy_message(&message);
    FINISH("a message cut short anywhere is refused");
}

static void test_queue_limit(void) {
    tp_struct_queue *queue = new_queue();
    char text[12];
    for (int i = 0; i < QUEUE_MAX_LEN; i++) {
        snprintf(text, sizeof text, "%d", i);
        CHECK(push_queue(queue, new_message(text, "1", "2", TYPE_MESSAGE_DATA)));
    }
    CHECK(!push_queue(queue, new_message("one too many", "1", "2", TYPE_MESSAGE_DATA)));
    tp_message message;
    for (int i = 0; i < 2; i++) {
        snprintf(text, sizeof text, "%d", i);
        CHECK(take_queue(queue, &message, 0));
        CHECK(strcmp(message.payload.payload_data, text) == 0);
        destroy_message(&message);
    }
    CHECK(queue->queue_size == QUEUE_MAX_LEN - 2);
    destroy_queue(queue);
    queue = new_queue();
    CHECK(!take_queue(queue, &message, 0));
    CHECK(!take_queue(queue, &message, 20));
    destroy_queue(queue);
    FINISH("a full queue refuses a message, and an empty one gives none after the wait");
}

enum { PRODUCERS = 4, PER_PRODUCER = 2000 };

static void *produce(void *argument) {
    tp_struct_queue *queue = ((void **)argument)[0];
    const char *name = ((void **)argument)[1];
    for (int i = 0; i < PER_PRODUCER; i++) {
        char text[12];
        snprintf(text, sizeof text, "%d", i);
        while (!push_queue(queue, new_message(text, "0", name, TYPE_MESSAGE_DATA)))
            sched_yield();
    }
    return NULL;
}

static void test_threads(void) {
    tp_struct_queue *queue = new_queue();
    char *names[PRODUCERS] = {"0", "1", "2", "3"};
    void *arguments[PRODUCERS][2];
    pthread_t threads[PRODUCERS];
    int next[PRODUCERS] = {0};
    for (int i = 0; i < PRODUCERS; i++) {
        arguments[i][0] = queue;
        arguments[i][1] = names[i];
        CHECK(pthread_create(&threads[i], NULL, produce, arguments[i]) == 0);
    }
    for (int i = 0; i < PRODUCERS * PER_PRODUCER; i++) {
        tp_message message;
        if (!take_queue(queue, &message, 60000)) {
            CHECK(!"a message came in 60 s");
            break;
        }
        int *expected = &next[atoi(message.header.origin_router_id)];
        CHECK(atoi(message.payload.payload_data) == *expected);
        (*expected)++;
        destroy_message(&message);
    }
    for (int i = 0; i < PRODUCERS; i++)
        pthread_join(threads[i], NULL);
    CHECK(queue->queue_size == 0);
    destroy_queue(queue);
    FINISH("four threads push 8000 messages and one takes them all, in the order of each thread");
}

static int answer_messages(void) {
    char *text = NULL;
    size_t capacity = 0;
    while (getdelim(&text, &capacity, '\0', stdin) > 0) {
        tp_message message;
        if (parse_message(text, &message)) {
            char *answer = to_string_message(message);
            fputs(answer, stdout);
            free(answer);
            destroy_message(&message);
        } else {
            fputs("refused", stdout);
        }
        putchar('\0');
    }
    free(text);
    return 0;
}

int main(int argc, char **argv) {
    (void)argv;
    if (argc > 1)
        return answer_messages();
    test_there_and_back();
    test_every_cut();
    test_queue_limit();
    test_threads();
    return failures == 0 ? 0 : 1;
}
