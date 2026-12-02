#include "workload.h"
#include "seeded_random.h"
#include "support.h"
#include <ctype.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#define LINE_SIZE 256
#define SEPARATORS " \t\r\n"

struct reader {
    const char *file_name;
    int line;
    char *error;
    size_t error_size;
};

static bool fail(const struct reader *reader, const char *format, ...) {
    int length = snprintf(reader->error, reader->error_size, "%s:%d: ", reader->file_name, reader->line);
    if (length > 0 && (size_t)length < reader->error_size) {
        va_list arguments;
        va_start(arguments, format);
        vsnprintf(reader->error + length, reader->error_size - (size_t)length, format, arguments);
        va_end(arguments);
    }
    return false;
}

static void add_process(struct workload *workload, struct process process) {
    int count = workload->count;
    if ((count & (count - 1)) == 0) // the array doubles at every power of two, which is when it is full
        workload->processes =
            resize_array(workload->processes, count > 0 ? 2 * (size_t)count : 1, sizeof process);
    workload->processes[workload->count++] = process;
}

static bool is_name(const char *text) {
    for (; *text != '\0'; text++)
        if (!isalnum((unsigned char)*text) && strchr("-_.", *text) == NULL)
            return false;
    return true;
}

static int compare_names(const void *a, const void *b) {
    return strcmp(*(const char *const *)a, *(const char *const *)b);
}

// Two processes with one name could not be told apart in the chart. Sorting puts equal names side by side.
static const char *find_repeated_name(const struct workload *workload) {
    const char **names = resize_array(NULL, (size_t)workload->count, sizeof *names), *repeated = NULL;
    for (int i = 0; i < workload->count; i++)
        names[i] = workload->processes[i].name;
    qsort(names, (size_t)workload->count, sizeof *names, compare_names);
    for (int i = 1; i < workload->count && repeated == NULL; i++)
        if (strcmp(names[i - 1], names[i]) == 0)
            repeated = names[i];
    free(names);
    return repeated;
}

static bool read_process(const struct reader *reader, char *line, struct process *process) {
    char *name = strtok(line, SEPARATORS), *arrival = strtok(NULL, SEPARATORS);
    char *burst = arrival != NULL ? strtok(NULL, SEPARATORS) : NULL;
    char *priority = burst != NULL ? strtok(NULL, SEPARATORS) : NULL;
    if (burst == NULL)
        return fail(reader, "expected 'name arrival burst [priority]'");
    if (priority != NULL && strtok(NULL, SEPARATORS) != NULL)
        return fail(reader, "more than four fields; a name has no spaces, and a comment starts with #");
    if (strlen(name) >= NAME_SIZE || !is_name(name))
        return fail(reader, "the name '%s' needs at most %d letters, digits, '-', '_' or '.'", name,
                    NAME_SIZE - 1);
    strcpy(process->name, name);
    process->priority = 0;
    if (!parse_number(arrival, 0, MAXIMUM_ARRIVAL, &process->arrival))
        return fail(reader, "the arrival time '%s' is not a whole number from 0 to %d", arrival,
                    MAXIMUM_ARRIVAL);
    if (!parse_number(burst, 1, MAXIMUM_TOTAL_BURST, &process->burst))
        return fail(reader, "the burst time '%s' is not a whole number from 1 to %d", burst,
                    MAXIMUM_TOTAL_BURST);
    if (priority != NULL && !parse_number(priority, 0, MAXIMUM_PRIORITY, &process->priority))
        return fail(reader, "the priority '%s' is not a whole number from 0 (most urgent) to %d", priority,
                    MAXIMUM_PRIORITY);
    return true;
}

static bool read_lines(FILE *file, struct reader *reader, struct workload *workload) {
    char line[LINE_SIZE];
    int total_burst = 0;
    while (fgets(line, sizeof line, file) != NULL) {
        reader->line++;
        if (strchr(line, '\n') == NULL && !feof(file))
            return fail(reader, "the line is longer than %d characters", LINE_SIZE - 2);
        line[strcspn(line, "#")] = '\0';
        if (line[strspn(line, SEPARATORS)] == '\0')
            continue;
        struct process process;
        if (!read_process(reader, line, &process))
            return false;
        if (workload->count == MAXIMUM_PROCESSES)
            return fail(reader, "more than %d processes", MAXIMUM_PROCESSES);
        if (process.burst > MAXIMUM_TOTAL_BURST - total_burst)
            return fail(reader, "the burst times add up to more than %d", MAXIMUM_TOTAL_BURST);
        total_burst += process.burst;
        add_process(workload, process);
    }
    if (ferror(file))
        return fail(reader, "the file could not be read to its end");
    if (workload->count == 0)
        return fail(reader, "no process; each line is 'name arrival burst [priority]'");
    const char *repeated = find_repeated_name(workload);
    if (repeated != NULL)
        return fail(reader, "two processes are called '%s'; give each one its own name", repeated);
    return true;
}

bool read_workload(FILE *file, const char *file_name, struct workload *workload, char *error,
                   size_t error_size) {
    struct reader reader = {file_name, 0, error, error_size};
    *workload = (struct workload){NULL, 0};
    if (read_lines(file, &reader, workload))
        return true;
    free_workload(workload);
    return false;
}

void generate_workload(const struct workload_recipe *recipe, struct workload *workload) {
    static const char *const names[] = {"goblin", "waffle", "yeti",  "kazoo",
                                        "llama",  "turnip", "ninja", "sock"};
    int name_count = (int)(sizeof names / sizeof names[0]), arrival = 0;
    uint64_t state = recipe->seed;
    *workload = (struct workload){NULL, 0};
    for (int i = 0; i < recipe->count; i++) {
        struct process process;
        char name[2 * NAME_SIZE];
        snprintf(name, sizeof name, "%s-%d", names[i % name_count], i / name_count + 1);
        strcpy(process.name, name); // at most eleven characters, with MAXIMUM_PROCESSES
        if (i > 0)
            arrival += random_geometric(&state, recipe->mean_gap);
        process.arrival = arrival;
        process.burst = 1 + random_geometric(&state, recipe->mean_burst - 1);
        process.priority = 1 + random_below(&state, recipe->priorities);
        add_process(workload, process);
    }
}

void write_workload(FILE *file, const struct workload *workload) {
    fprintf(file, "# %-*s  arrival  burst  priority\n", NAME_SIZE - 3, "name");
    for (int i = 0; i < workload->count; i++) {
        const struct process *process = &workload->processes[i];
        fprintf(file, "%-*s  %7d  %5d  %8d\n", NAME_SIZE - 1, process->name, process->arrival, process->burst,
                process->priority);
    }
}

void free_workload(struct workload *workload) {
    free(workload->processes);
    *workload = (struct workload){NULL, 0};
}
