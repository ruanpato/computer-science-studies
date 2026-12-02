// Unit tests of the circular array, the queue and the deque. The random ones do the same operations on a
// plain array that shifts its items, and compare the two after every operation.
#include "../../tests/check.h"
#include "../../tests/check_malloc.h"
#include "../../tests/random.h"
#include "../deque.h"
#include "../queue.h"
#include <stdint.h>
#include <string.h>

#define OPERATIONS 20000
#define MODEL_SIZE 200

// An empty queue gives nothing, and still works after it was emptied.
static void test_empty(void) {
    queue_t queue;
    int value = 42;
    CHECK(queue_init(&queue, sizeof value, 0));
    CHECK(queue_count(&queue) == 0 && queue_peek(&queue) == NULL);
    CHECK(!queue_dequeue(&queue, &value) && value == 42);
    CHECK(queue_enqueue(&queue, &value) && queue_dequeue(&queue, NULL));
    CHECK(queue_count(&queue) == 0 && queue_peek(&queue) == NULL && !queue_dequeue(&queue, &value));
    queue_free(&queue);

    deque_t deque;
    CHECK(deque_init(&deque, sizeof value, 3));
    CHECK(deque_peek_front(&deque) == NULL && deque_peek_back(&deque) == NULL);
    CHECK(!deque_pop_front(&deque, &value) && !deque_pop_back(&deque, &value) && value == 42);
    deque_free(&deque);
}

// With one item, the front and the back of a deque are the same item, whichever end it came in and goes out.
static void test_single(void) {
    for (int ends = 0; ends < 4; ends++) {
        deque_t deque;
        int value = 7, out = 0;
        CHECK(deque_init(&deque, sizeof value, 1));
        CHECK(ends & 1 ? deque_push_front(&deque, &value) : deque_push_back(&deque, &value));
        CHECK(deque_count(&deque) == 1 && deque_peek_front(&deque) == deque_peek_back(&deque));
        CHECK(*(const int *)deque_peek_front(&deque) == 7);
        CHECK(ends & 2 ? deque_pop_front(&deque, &out) : deque_pop_back(&deque, &out));
        CHECK(out == 7 && deque_count(&deque) == 0);
        deque_free(&deque);
    }
}

// The back goes around the end of the array into the slots that the front gave up, without growing.
static void test_wrap_around(void) {
    queue_t queue;
    int out;
    CHECK(queue_init(&queue, sizeof out, 4));
    for (int i = 0; i < 4; i++)
        CHECK(queue_enqueue(&queue, &i));
    for (int i = 4; i < 103; i++) {
        CHECK(queue_dequeue(&queue, &out) && out == i - 4);
        CHECK(queue_enqueue(&queue, &i) && queue.items.capacity == 4);
    }
    CHECK(queue.items.head == 3 && queue_count(&queue) == 4);
    // Full, with its items in two runs: one more has to copy both of them in order.
    int last = 103;
    CHECK(queue_enqueue(&queue, &last) && queue.items.capacity == 8 && queue.items.head == 0);
    for (int i = 99; i <= 103; i++)
        CHECK(queue_dequeue(&queue, &out) && out == i);
    queue_free(&queue);
}

// Pushing at the front of a new deque starts at the last slot and comes down.
static void test_front_of_deque(void) {
    deque_t deque;
    CHECK(deque_init(&deque, sizeof(int), 4));
    for (int i = 0; i < 5; i++)
        CHECK(deque_push_front(&deque, &i));
    CHECK(deque.items.capacity == 8 && deque.items.head == 7);
    for (int i = 0; i < 5; i++)
        CHECK(*(int *)circular_array_at(&deque.items, (size_t)i) == 4 - i);
    CHECK(circular_array_at(&deque.items, 5) == NULL);
    deque_free(&deque);
}

// The array grows by doubling: n items cost fewer than 2n copies in all.
static void test_growth(void) {
    queue_t queue;
    size_t copies = 0;
    CHECK(queue_init(&queue, sizeof(int), 0));
    for (int i = 0; i < 1000; i++) {
        size_t capacity = queue.items.capacity;
        CHECK(queue_enqueue(&queue, &i));
        if (queue.items.capacity != capacity) {
            CHECK(queue.items.capacity == (capacity == 0 ? 4 : 2 * capacity));
            copies += (size_t)i;
        }
    }
    CHECK(queue.items.capacity == 1024 && copies < 2000);
    queue_free(&queue);
}

// Items of any size are copied whole.
static void test_large_items(void) {
    typedef struct {
        char text[100];
        double number;
    } record_t;
    deque_t deque;
    record_t in = {"", 0.0}, out;
    CHECK(deque_init(&deque, sizeof in, 0));
    for (int i = 0; i < 50; i++) {
        memset(in.text, 'a' + i % 26, sizeof in.text);
        in.number = i / 2.0;
        CHECK(deque_push_back(&deque, &in));
    }
    for (int i = 49; i >= 0; i--) {
        CHECK(deque_pop_back(&deque, &out) && out.number == i / 2.0);
        CHECK(out.text[0] == 'a' + i % 26 && out.text[99] == out.text[0]);
    }
    deque_free(&deque);
}

// When there is no memory, an insertion fails and the items stay as they were.
static void test_no_memory(void) {
    queue_t queue;
    allocations_left = 0;
    CHECK(!queue_init(&queue, sizeof(int), 2) && queue_count(&queue) == 0);
    CHECK(queue_init(&queue, sizeof(int), 0));
    int value = 1;
    CHECK(!queue_enqueue(&queue, &value) && queue_count(&queue) == 0);
    allocations_left = 1;
    for (value = 1; value <= 4; value++)
        CHECK(queue_enqueue(&queue, &value));
    CHECK(!queue_enqueue(&queue, &value) && queue_count(&queue) == 4);
    CHECK(!circular_array_push_front(&queue.items, &value) && queue_count(&queue) == 4);
    for (int i = 1; i <= 4; i++)
        CHECK(queue_dequeue(&queue, &value) && value == i);
    allocations_left = -1;
    queue_free(&queue);
    // More bytes than a size_t can count is the same as no memory.
    CHECK(!circular_array_init(&queue.items, sizeof(int), SIZE_MAX / 2));
    circular_array_free(&queue.items);
}

// The reference: the items from position 0 on, shifted when one goes in or out at the front.
typedef struct {
    int items[MODEL_SIZE];
    int count;
} model_t;

static void model_insert(model_t *model, int position, int value) {
    memmove(model->items + position + 1, model->items + position,
            (size_t)(model->count - position) * sizeof(int));
    model->items[position] = value;
    model->count++;
}

static int model_remove(model_t *model, int position) {
    int value = model->items[position];
    model->count--;
    memmove(model->items + position, model->items + position + 1,
            (size_t)(model->count - position) * sizeof(int));
    return value;
}

static bool same_items(const circular_array_t *array, const model_t *model) {
    if (array->count != (size_t)model->count || array->count > array->capacity)
        return false;
    for (int i = 0; i < model->count; i++)
        if (*(int *)circular_array_at(array, (size_t)i) != model->items[i])
            return false;
    return true;
}

// The operations come in phases that mostly add and phases that mostly remove, so that the array is empty,
// full and wrapped around many times.
static bool should_add(random_t *random, int operation, int count) {
    int chance = operation / 500 % 2 == 0 ? 70 : 30;
    return count == 0 ? random_below(random, 100) < 90
                      : count < MODEL_SIZE && random_below(random, 100) < chance;
}

static void test_random_queue(uint32_t seed) {
    random_t random = {seed};
    model_t model = {{0}, 0};
    queue_t queue;
    bool same = queue_init(&queue, sizeof(int), 0);
    for (int i = 0; i < OPERATIONS && same; i++) {
        if (should_add(&random, i, model.count)) {
            int value = random_below(&random, 1000);
            same = queue_enqueue(&queue, &value);
            model_insert(&model, model.count, value);
        } else {
            int value = -1;
            same = queue_dequeue(&queue, &value) == (model.count > 0);
            if (model.count > 0)
                same = same && value == model_remove(&model, 0);
        }
        const int *front = queue_peek(&queue);
        same = same && same_items(&queue.items, &model) && queue_count(&queue) == (size_t)model.count;
        same = same && (model.count == 0 ? front == NULL : *front == model.items[0]);
    }
    CHECK(same);
    queue_free(&queue);
}

static void test_random_deque(uint32_t seed) {
    random_t random = {seed};
    model_t model = {{0}, 0};
    deque_t deque;
    bool same = deque_init(&deque, sizeof(int), 1);
    for (int i = 0; i < OPERATIONS && same; i++) {
        bool at_front = random_below(&random, 2) == 0;
        if (should_add(&random, i, model.count)) {
            int value = random_below(&random, 1000);
            same = at_front ? deque_push_front(&deque, &value) : deque_push_back(&deque, &value);
            model_insert(&model, at_front ? 0 : model.count, value);
        } else {
            int value = -1;
            same = (at_front ? deque_pop_front(&deque, &value) : deque_pop_back(&deque, &value)) ==
                   (model.count > 0);
            if (model.count > 0)
                same = same && value == model_remove(&model, at_front ? 0 : model.count - 1);
        }
        const int *front = deque_peek_front(&deque), *back = deque_peek_back(&deque);
        same = same && same_items(&deque.items, &model) && deque_count(&deque) == (size_t)model.count;
        same = same && (model.count == 0 ? front == NULL && back == NULL
                                         : *front == model.items[0] && *back == model.items[model.count - 1]);
    }
    CHECK(same);
    deque_free(&deque);
}

int main(void) {
    test_empty();
    test_single();
    test_wrap_around();
    test_front_of_deque();
    test_growth();
    test_large_items();
    test_no_memory();
    for (uint32_t seed = 1; seed <= 5; seed++) {
        test_random_queue(seed);
        test_random_deque(seed);
    }
    return report("queue and deque");
}
