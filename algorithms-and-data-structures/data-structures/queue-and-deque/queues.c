// A queue and a deque of names, changed by commands. After each one it draws the array behind the structure,
// so that the front can be seen moving around it. Type help for the commands.
#include "../common/console.h"
#include "deque.h"
#include "queue.h"
#include <stdio.h>
#include <string.h>

#define NAME_SIZE 13 // a name has at most 12 characters
#define CAPACITY 4

typedef struct {
    char text[NAME_SIZE];
} name_t;

static const char *const help = "The queue, first in, first out:\n"
                                "  enqueue NAME...     put names at the back\n"
                                "  dequeue             take the name at the front\n"
                                "  peek                say who is at the front\n"
                                "The deque, which works at both ends:\n"
                                "  push-front NAME...  push-back NAME...\n"
                                "  pop-front           pop-back\n"
                                "  peek-front          peek-back\n"
                                "Both:\n"
                                "  show                draw both arrays\n"
                                "  help                this text\n"
                                "  quit                leave\n";

static void draw_rule(size_t capacity, int width) {
    printf("       ");
    for (size_t slot = 0; slot < capacity; slot++) {
        putchar('+');
        for (int i = 0; i < width + 2; i++)
            putchar('-');
    }
    printf("+\n");
}

// Prints a text in the cell of a slot, after the spaces that the cells before it still have to print.
static void print_cell(const char *text, int width, int *spaces) {
    if (*text != '\0') {
        printf("%*s%s", *spaces, "", text);
        *spaces = -(int)strlen(text);
    }
    *spaces += width + 3;
}

// Draws the slots in the order of the memory, with the first and the last items marked, and then lists the
// items in the order of the structure.
static void draw(const char *title, const circular_array_t *array) {
    int width = 5;
    for (size_t i = 0; i < array->count; i++) {
        int length = (int)strlen(circular_array_at(array, i));
        if (length > width)
            width = length;
    }
    printf("%s: %zu of %zu slots in use\n", title, array->count, array->capacity);
    printf("  slot ");
    int spaces = 2;
    for (size_t slot = 0; slot < array->capacity; slot++) {
        char number[24];
        snprintf(number, sizeof number, "%zu", slot);
        print_cell(number, width, &spaces);
    }
    printf("\n");
    draw_rule(array->capacity, width);
    printf("       ");
    for (size_t slot = 0; slot < array->capacity; slot++) {
        // How far the slot is from the head, going around the end of the array.
        size_t position = (slot + array->capacity - array->head) % array->capacity;
        const char *text = position < array->count ? circular_array_at(array, position) : "";
        color_t color = position == 0 ? GREEN : position + 1 == array->count ? YELLOW : NO_COLOR_AT_ALL;
        printf("| %s%-*s%s ", color_on(color), width, text, color_off());
    }
    printf("|\n");
    draw_rule(array->capacity, width);
    if (array->count == 0)
        return;
    printf("       ");
    spaces = 2;
    for (size_t slot = 0; slot < array->capacity; slot++) {
        size_t position = (slot + array->capacity - array->head) % array->capacity;
        bool front = position == 0, back = position + 1 == array->count;
        print_cell(front && back ? "both" : front ? "front" : back ? "back" : "", width, &spaces);
    }
    printf("\n  order  ");
    for (size_t i = 0; i < array->count; i++)
        printf("%s%s", i == 0 ? "" : ", ", (const char *)circular_array_at(array, i));
    printf("\n");
}

typedef bool (*add_t)(void *structure, const void *item);

static bool add_to_queue(void *queue, const void *item) {
    return queue_enqueue(queue, item);
}

static bool add_to_front(void *deque, const void *item) {
    return deque_push_front(deque, item);
}

static bool add_to_back(void *deque, const void *item) {
    return deque_push_back(deque, item);
}

// Adds each name of the rest of the line, and says when the array had to grow.
static void add_names(const char *title, void *structure, const circular_array_t *array, add_t add,
                      char *rest) {
    if (*rest == '\0') {
        printf("Who? Type one or more names after the command, as in: enqueue Duck Moose\n");
        return;
    }
    while (*rest != '\0') {
        const char *word = next_word(&rest);
        name_t name = {""};
        size_t capacity = array->capacity;
        if (strlen(word) >= NAME_SIZE) {
            printf("%s is too long: a name has at most %d characters.\n", word, NAME_SIZE - 1);
            continue;
        }
        strcpy(name.text, word);
        if (!add(structure, &name)) {
            printf("There is no memory for %s.\n", word);
            break;
        }
        if (array->capacity != capacity)
            printf("The array was full: %s made it grow from %zu to %zu slots, and %zu names were copied.\n",
                   word, capacity, array->capacity, array->count - 1);
    }
    draw(title, array);
}

static void took(const char *title, const circular_array_t *array, bool found, const name_t *name) {
    if (!found) {
        printf("The %s is empty: there is nobody to take out.\n", title);
        return;
    }
    printf("%s left.\n", name->text);
    draw(title, array);
}

static void peeked(const char *title, const char *end, const name_t *name) {
    if (name == NULL)
        printf("The %s is empty.\n", title);
    else
        printf("%s is at the %s.\n", name->text, end);
}

// Runs one command. Returns false when it is the one that ends the program.
static bool run(char *line, queue_t *queue, deque_t *deque) {
    char *rest = line;
    const char *command = next_word(&rest);
    name_t name;
    bool found;
    if (*command == '\0')
        return true;
    if (strcmp(command, "quit") == 0)
        return false;
    if (strcmp(command, "help") == 0) {
        printf("%s", help);
    } else if (strcmp(command, "show") == 0) {
        draw("queue", &queue->items);
        draw("deque", &deque->items);
    } else if (strcmp(command, "enqueue") == 0) {
        add_names("queue", queue, &queue->items, add_to_queue, rest);
    } else if (strcmp(command, "dequeue") == 0) {
        found = queue_dequeue(queue, &name);
        took("queue", &queue->items, found, &name);
    } else if (strcmp(command, "peek") == 0) {
        peeked("queue", "front", queue_peek(queue));
    } else if (strcmp(command, "push-front") == 0) {
        add_names("deque", deque, &deque->items, add_to_front, rest);
    } else if (strcmp(command, "push-back") == 0) {
        add_names("deque", deque, &deque->items, add_to_back, rest);
    } else if (strcmp(command, "pop-front") == 0) {
        found = deque_pop_front(deque, &name);
        took("deque", &deque->items, found, &name);
    } else if (strcmp(command, "pop-back") == 0) {
        found = deque_pop_back(deque, &name);
        took("deque", &deque->items, found, &name);
    } else if (strcmp(command, "peek-front") == 0) {
        peeked("deque", "front", deque_peek_front(deque));
    } else if (strcmp(command, "peek-back") == 0) {
        peeked("deque", "back", deque_peek_back(deque));
    } else {
        printf("There is no command %s. Type help to see them.\n", command);
    }
    return true;
}

int main(int argc, char **argv) {
    queue_t queue;
    deque_t deque;
    char line[200];
    if (!console_start(argc, argv))
        return 2;
    bool ready = queue_init(&queue, sizeof(name_t), CAPACITY);
    ready = deque_init(&deque, sizeof(name_t), CAPACITY) && ready;
    if (ready) {
        printf("A queue and a deque of names, each on a circular array of %d slots. Type help for the "
               "commands.\n",
               CAPACITY);
        while (read_command(line, sizeof line) && run(line, &queue, &deque))
            ;
    } else {
        fprintf(stderr, "There is no memory for the two arrays.\n");
    }
    queue_free(&queue);
    deque_free(&deque);
    return ready ? 0 : 1;
}
