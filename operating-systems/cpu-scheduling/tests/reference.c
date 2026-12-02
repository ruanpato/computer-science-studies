#include "reference.h"
#include "../support.h"
#include <stdlib.h>
#include <string.h>

struct entry {
    int process, level, waited;
};

struct machine {
    const struct workload *workload;
    const char *policy;
    int quantum, ageing;
    int *left;          // the CPU time each process still needs
    struct entry *line; // who waits, in the order in which they got in line
    int length;
    int running, running_level, used; // used: how much of the quantum is gone
};

static bool is(const struct machine *machine, const char *policy) {
    return strcmp(machine->policy, policy) == 0;
}

static void join(struct machine *machine, int process, int level) {
    machine->line[machine->length++] = (struct entry){process, level, 0};
}

static struct entry quit(struct machine *machine, int place) {
    struct entry entry = machine->line[place];
    for (machine->length--; place < machine->length; place++)
        machine->line[place] = machine->line[place + 1];
    return entry;
}

// Whether process a goes before process b, in the policies without queues.
static bool beats(const struct machine *machine, int a, int b) {
    const struct process *left = &machine->workload->processes[a], *right = &machine->workload->processes[b];
    if ((is(machine, "sjf") || is(machine, "srtf")) && machine->left[a] != machine->left[b])
        return machine->left[a] < machine->left[b];
    if ((is(machine, "priority") || is(machine, "priority-preemptive")) && left->priority != right->priority)
        return left->priority < right->priority;
    return left->arrival != right->arrival ? left->arrival < right->arrival : a < b;
}

static int find_next(const struct machine *machine) {
    int best = 0;
    for (int i = 1; i < machine->length; i++) {
        if (is(machine, "multilevel")) {
            if (machine->line[i].level < machine->line[best].level)
                best = i;
        } else if (!is(machine, "rr") &&
                   beats(machine, machine->line[i].process, machine->line[best].process)) {
            best = i;
        }
    }
    return best;
}

static bool should_preempt(const struct machine *machine, struct entry next) {
    const struct process *processes = machine->workload->processes;
    if (is(machine, "srtf"))
        return machine->left[next.process] < machine->left[machine->running];
    if (is(machine, "priority-preemptive"))
        return processes[next.process].priority < processes[machine->running].priority;
    return is(machine, "multilevel") && next.level < machine->running_level;
}

static void move_up(struct machine *machine) {
    int top = MAXIMUM_PRIORITY;
    for (int i = 0; i < machine->workload->count; i++)
        if (machine->workload->processes[i].priority < top)
            top = machine->workload->processes[i].priority;
    for (int level = top + 1; level <= MAXIMUM_PRIORITY; level++)
        for (int i = 0; i < machine->length;)
            if (machine->line[i].level == level && machine->line[i].waited >= machine->ageing) {
                struct entry entry = quit(machine, i);
                join(machine, entry.process, level - 1);
            } else {
                i++;
            }
}

static void stop_running(struct machine *machine) {
    join(machine, machine->running, machine->workload->processes[machine->running].priority);
    machine->running = -1;
}

static void decide(struct machine *machine, int now) {
    for (int i = 0; i < machine->workload->count; i++)
        if (machine->workload->processes[i].arrival == now)
            join(machine, i, machine->workload->processes[i].priority);
    if (machine->running >= 0 && machine->left[machine->running] == 0)
        machine->running = -1;
    if (machine->running >= 0 && (is(machine, "rr") || is(machine, "multilevel")) &&
        machine->used == machine->quantum)
        stop_running(machine);
    if (is(machine, "multilevel"))
        move_up(machine);
    if (machine->running >= 0 && machine->length > 0 &&
        should_preempt(machine, machine->line[find_next(machine)]))
        stop_running(machine);
    if (machine->running < 0 && machine->length > 0) {
        struct entry next = quit(machine, find_next(machine));
        machine->running = next.process;
        machine->running_level = next.level;
        machine->used = 0;
    }
}

int *simulate_by_ticks(const struct workload *workload, const char *policy, int quantum, int ageing,
                       int *end) {
    size_t count = (size_t)workload->count;
    struct machine machine = {.workload = workload, .policy = policy, .quantum = quantum, .ageing = ageing};
    machine.running = -1;
    machine.left = resize_array(NULL, count, sizeof *machine.left);
    machine.line = resize_array(NULL, count, sizeof *machine.line);
    int total = 0, last_arrival = 0;
    for (int i = 0; i < workload->count; i++) {
        machine.left[i] = workload->processes[i].burst;
        total += machine.left[i];
        if (workload->processes[i].arrival > last_arrival)
            last_arrival = workload->processes[i].arrival;
    }
    int *owners = resize_array(NULL, (size_t)(last_arrival + total), sizeof *owners), now = 0;
    for (; total > 0; now++) {
        decide(&machine, now);
        owners[now] = machine.running;
        for (int i = 0; i < machine.length; i++)
            machine.line[i].waited++;
        if (machine.running >= 0) {
            machine.left[machine.running]--;
            machine.used++;
            total--;
        }
    }
    free(machine.left);
    free(machine.line);
    *end = now;
    return owners;
}
