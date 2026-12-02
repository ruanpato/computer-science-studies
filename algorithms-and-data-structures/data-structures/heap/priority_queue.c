// A to-do list on a min-heap: the task with the smallest number goes first, and among equal numbers, the one
// that came first. After each command it prints the array and the tree that it stands for, and counts the
// comparisons the heap made. Type help for the commands.
#include "../common/console.h"
#include "../common/tree_drawing.h"
#include "heap.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NAME_SIZE 41 // the name of a task has at most 40 characters
#define MAXIMUM_DRAWN 31
#define MAXIMUM_NUMBERS 64

typedef struct {
    int priority;
    unsigned arrival;
    char name[NAME_SIZE];
} task_t;

static const char *const help =
    "  insert PRIORITY TASK  add a task; the smallest priority goes first\n"
    "  next                  take the first task out\n"
    "  peek                  show the first task and leave it there\n"
    "  build NUMBER...       replace the list with one unnamed task per priority\n"
    "  sort NUMBER...        sort numbers with the heap sort, apart from the list\n"
    "  show                  draw the heap\n"
    "  list                  each task, by its place in the array\n"
    "  help                  this text\n"
    "  quit                  leave\n";

static unsigned long comparisons;

static int compare_tasks(const void *a, const void *b) {
    const task_t *first = a, *second = b;
    comparisons++;
    if (first->priority != second->priority)
        return first->priority < second->priority ? -1 : 1;
    return first->arrival < second->arrival ? -1 : first->arrival > second->arrival;
}

static int compare_ints(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

static const task_t *task_at(const heap_t *heap, size_t position) {
    return (const task_t *)(const void *)heap->items + position;
}

static int child(const heap_t *heap, size_t position) {
    return position < heap->count ? (int)position : NO_CHILD;
}

static void draw(const heap_t *heap) {
    drawn_node_t nodes[MAXIMUM_DRAWN];
    if (heap->count == 0) {
        printf("The heap is empty.\n");
        return;
    }
    if (heap->count > MAXIMUM_DRAWN) {
        printf("The heap has %zu tasks; it is drawn with up to %d.\n", heap->count, MAXIMUM_DRAWN);
        return;
    }
    printf("  array ");
    for (size_t i = 0; i < heap->count; i++)
        printf(" %d", task_at(heap, i)->priority);
    printf("\n\n");
    for (size_t i = 0; i < heap->count; i++) {
        snprintf(nodes[i].label, LABEL_SIZE, "%d", task_at(heap, i)->priority);
        nodes[i].color = i == 0 ? GREEN : NO_COLOR_AT_ALL;
        nodes[i].left = child(heap, 2 * i + 1);
        nodes[i].right = child(heap, 2 * i + 2);
    }
    if (!draw_tree(nodes, (int)heap->count, 4))
        printf("There is no memory to draw the tree.\n");
    printf("\n");
}

static void list(const heap_t *heap) {
    if (heap->count == 0) {
        printf("There is nothing to do.\n");
        return;
    }
    printf("  place  parent  priority  task\n");
    for (size_t i = 0; i < heap->count; i++) {
        if (i == 0)
            printf("  %5d  %6s", 0, "-");
        else
            printf("  %5zu  %6zu", i, (i - 1) / 2);
        printf("  %8d  %s\n", task_at(heap, i)->priority, task_at(heap, i)->name);
    }
}

static const char *plural(unsigned long count) {
    return count == 1 ? "" : "s";
}

static void insert(heap_t *heap, unsigned *arrivals, char *rest) {
    task_t task = {0, *arrivals, ""};
    if (!parse_int(next_word(&rest), &task.priority) || *rest == '\0') {
        printf("Type a whole number and the task, as in: insert 2 feed the dragon\n");
        return;
    }
    if (strlen(rest) >= NAME_SIZE) {
        printf("That task is too long: it can have at most %d characters.\n", NAME_SIZE - 1);
        return;
    }
    strcpy(task.name, rest);
    comparisons = 0;
    if (!heap_insert(heap, &task)) {
        printf("There is no memory for one more task.\n");
        return;
    }
    (*arrivals)++;
    printf("Added with %lu comparison%s.\n", comparisons, plural(comparisons));
    draw(heap);
}

static void next(heap_t *heap) {
    task_t task;
    comparisons = 0;
    if (!heap_extract_min(heap, &task)) {
        printf("There is nothing to do.\n");
        return;
    }
    printf("Next: %s%s%s (priority %d), taken out with %lu comparison%s.\n", color_on(GREEN), task.name,
           color_off(), task.priority, comparisons, plural(comparisons));
    draw(heap);
}

// Reads the numbers of the rest of the line. Returns how many there are, or 0 after a message.
static int read_numbers(const char *command, char *rest, int *numbers) {
    int count = 0;
    bool numbers_only = true;
    while (*rest != '\0' && count < MAXIMUM_NUMBERS && numbers_only)
        numbers_only = parse_int(next_word(&rest), &numbers[count++]);
    if (count > 0 && *rest == '\0' && numbers_only)
        return count;
    printf("Type from 1 to %d whole numbers, as in: %s 5 3 8 1\n", MAXIMUM_NUMBERS, command);
    return 0;
}

static void build(heap_t *heap, unsigned *arrivals, char *rest) {
    int numbers[MAXIMUM_NUMBERS];
    task_t tasks[MAXIMUM_NUMBERS];
    int count = read_numbers("build", rest, numbers);
    if (count == 0)
        return;
    for (int i = 0; i < count; i++) {
        tasks[i] = (task_t){numbers[i], *arrivals + (unsigned)i, ""};
        snprintf(tasks[i].name, NAME_SIZE, "mystery task %d", i + 1);
    }
    comparisons = 0;
    if (!heap_build(heap, tasks, (size_t)count)) {
        printf("There is no memory for that many tasks.\n");
        return;
    }
    *arrivals += (unsigned)count;
    printf("Built from %d number%s with %lu comparison%s, less than 2 per number.\n", count,
           plural((unsigned long)count), comparisons, plural(comparisons));
    draw(heap);
}

static void sort(char *rest) {
    int numbers[MAXIMUM_NUMBERS];
    int count = read_numbers("sort", rest, numbers);
    if (count == 0)
        return;
    comparisons = 0;
    heap_sort(numbers, (size_t)count, sizeof numbers[0], compare_ints);
    printf("Sorted with %lu comparison%s:", comparisons, plural(comparisons));
    for (int i = 0; i < count; i++)
        printf(" %d", numbers[i]);
    printf("\n");
}

// Runs one command. Returns false when it is the one that ends the program.
static bool run(char *line, heap_t *heap, unsigned *arrivals) {
    char *rest = line;
    const char *command = next_word(&rest);
    if (*command == '\0')
        return true;
    if (strcmp(command, "quit") == 0)
        return false;
    if (strcmp(command, "help") == 0) {
        printf("%s", help);
    } else if (strcmp(command, "insert") == 0) {
        insert(heap, arrivals, rest);
    } else if (strcmp(command, "next") == 0) {
        next(heap);
    } else if (strcmp(command, "peek") == 0) {
        const task_t *task = heap_peek(heap);
        if (task == NULL)
            printf("There is nothing to do.\n");
        else
            printf("First: %s (priority %d)\n", task->name, task->priority);
    } else if (strcmp(command, "build") == 0) {
        build(heap, arrivals, rest);
    } else if (strcmp(command, "sort") == 0) {
        sort(rest);
    } else if (strcmp(command, "show") == 0) {
        draw(heap);
    } else if (strcmp(command, "list") == 0) {
        list(heap);
    } else {
        printf("There is no command %s. Type help to see them.\n", command);
    }
    return true;
}

int main(int argc, char **argv) {
    heap_t heap;
    unsigned arrivals = 0;
    char line[400];
    if (!console_start(argc, argv))
        return 2;
    heap_init(&heap, sizeof(task_t), compare_tasks);
    printf("A to-do list on a min-heap. Type help for the commands.\n");
    while (read_command(line, sizeof line) && run(line, &heap, &arrivals))
        ;
    heap_free(&heap);
    return 0;
}
