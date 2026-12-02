#include "scheduler.h"
#include "support.h"
#include <limits.h>
#include <stdlib.h>
#include <string.h>

// ---------------------------------------------------------------- policies

static int no_key(const struct job *job) {
    (void)job;
    return 0;
}

static int remaining_key(const struct job *job) {
    return job->remaining;
}

static int priority_key(const struct job *job) {
    return job->process->priority;
}

static int level_key(const struct job *job) {
    return job->level;
}

const struct policy policies[] = {
    {.name = "fcfs",
     .title = "first come, first served",
     .rule = "the process that arrived first, until it finishes",
     .key = no_key},
    {.name = "sjf",
     .title = "shortest job first",
     .rule = "the shortest burst, until it finishes",
     .key = remaining_key},
    {.name = "srtf",
     .title = "shortest remaining time first",
     .rule = "the shortest remaining time; a shorter arrival takes the CPU",
     .key = remaining_key,
     .preemptive = true},
    {.name = "priority",
     .title = "priority, non-preemptive",
     .rule = "the most urgent priority, until it finishes",
     .key = priority_key},
    {.name = "priority-preemptive",
     .title = "priority, preemptive",
     .rule = "the most urgent priority; a more urgent arrival takes the CPU",
     .key = priority_key,
     .preemptive = true},
    {.name = "rr",
     .title = "round-robin",
     .rule = "the front of the queue, for at most one quantum",
     .key = no_key,
     .by_ticket = true,
     .uses_quantum = true},
    {.name = "multilevel",
     .title = "multilevel queue with ageing",
     .rule = "a round-robin queue per priority; a long wait moves a process up",
     .key = level_key,
     .by_ticket = true,
     .preemptive = true,
     .uses_quantum = true,
     .uses_ageing = true},
};
const int policy_count = sizeof policies / sizeof policies[0];

const struct policy *find_policy(const char *name) {
    for (int i = 0; i < policy_count; i++)
        if (strcmp(policies[i].name, name) == 0)
            return &policies[i];
    return NULL;
}

// ---------------------------------------------------------------- the ready queue

struct simulation {
    const struct parameters *parameters;
    const struct observer *observer;
    struct job *jobs; // sorted by arrival, then by the order of the file
    int job_count;
    int arrived;        // how many of the jobs have arrived
    struct job **ready; // sorted: the first one is the choice of the policy
    int ready_count;
    int *ready_indexes; // what the observer sees
    int next_ticket;
    int top_level; // the most urgent priority of the workload
    int now;
    int last_event;      // the instant of the last event the observer saw, or -1
    struct job *running; // NULL while the CPU is idle
    int slice_end;       // when the quantum of the running process ends
};

static bool comes_before(const struct policy *policy, const struct job *a, const struct job *b) {
    int key_a = policy->key(a), key_b = policy->key(b);
    if (key_a != key_b)
        return key_a < key_b;
    if (policy->by_ticket)
        return a->ticket < b->ticket;
    return a < b; // the jobs are sorted by arrival and by the order of the file
}

static void notify(struct simulation *simulation, enum event event, const struct job *job) {
    const struct observer *observer = simulation->observer;
    if (observer == NULL)
        return;
    observer->event(observer->context, simulation->now, event, job->index,
                    simulation->now != simulation->last_event);
    simulation->last_event = simulation->now;
}

// The key of a job does not change while it waits in a queue, so the array stays sorted between two entries.
static void enter_queue(struct simulation *simulation, struct job *job, int level) {
    const struct policy *policy = simulation->parameters->policy;
    job->level = level;
    job->since = simulation->now;
    job->ticket = simulation->next_ticket++;
    int place = simulation->ready_count++;
    for (; place > 0 && comes_before(policy, job, simulation->ready[place - 1]); place--)
        simulation->ready[place] = simulation->ready[place - 1];
    simulation->ready[place] = job;
}

static struct job *leave_queue(struct simulation *simulation, int place) {
    struct job *job = simulation->ready[place];
    simulation->ready_count--;
    memmove(&simulation->ready[place], &simulation->ready[place + 1],
            (size_t)(simulation->ready_count - place) * sizeof job);
    return job;
}

// ---------------------------------------------------------------- what happens at one instant

static void admit_arrivals(struct simulation *simulation) {
    while (simulation->arrived < simulation->job_count &&
           simulation->jobs[simulation->arrived].process->arrival == simulation->now) {
        struct job *job = &simulation->jobs[simulation->arrived++];
        notify(simulation, ARRIVES, job);
        enter_queue(simulation, job, job->process->priority);
    }
}

static void give_up_cpu(struct simulation *simulation, enum event event) {
    struct job *job = simulation->running;
    simulation->running = NULL;
    notify(simulation, event, job);
    if (event != FINISHES)
        enter_queue(simulation, job, job->process->priority);
}

static void check_running(struct simulation *simulation) {
    if (simulation->running == NULL)
        return;
    if (simulation->running->remaining == 0)
        give_up_cpu(simulation, FINISHES);
    else if (simulation->slice_end == simulation->now)
        give_up_cpu(simulation, QUANTUM_ENDS);
}

static bool is_due_to_move_up(const struct simulation *simulation, const struct job *job) {
    return job->level > simulation->top_level &&
           simulation->now - job->since >= simulation->parameters->ageing;
}

// Those that move up at the same instant do so in the order of the queues, each one to the end of the next.
static void apply_ageing(struct simulation *simulation) {
    for (int place = 0; place < simulation->ready_count; place++)
        if (is_due_to_move_up(simulation, simulation->ready[place])) {
            struct job *job = leave_queue(simulation, place);
            notify(simulation, MOVES_UP, job);
            enter_queue(simulation, job, job->level - 1); // not after this place, so the loop misses nobody
        }
}

static void choose(struct simulation *simulation) {
    const struct policy *policy = simulation->parameters->policy;
    if (simulation->running != NULL && policy->preemptive && simulation->ready_count > 0 &&
        policy->key(simulation->ready[0]) < policy->key(simulation->running))
        give_up_cpu(simulation, LOSES_CPU);
    if (simulation->running == NULL && simulation->ready_count > 0) {
        simulation->running = leave_queue(simulation, 0);
        simulation->slice_end =
            policy->uses_quantum ? simulation->now + simulation->parameters->quantum : INT_MAX;
    }
}

static int earlier(int a, int b) {
    return a < b ? a : b;
}

// INT_MAX when nothing else will happen.
static int next_instant(const struct simulation *simulation) {
    int next = INT_MAX;
    if (simulation->arrived < simulation->job_count)
        next = simulation->jobs[simulation->arrived].process->arrival;
    if (simulation->running != NULL)
        next =
            earlier(next, earlier(simulation->now + simulation->running->remaining, simulation->slice_end));
    if (simulation->parameters->policy->uses_ageing)
        for (int i = 0; i < simulation->ready_count; i++)
            if (simulation->ready[i]->level > simulation->top_level)
                next = earlier(next, simulation->ready[i]->since + simulation->parameters->ageing);
    return next;
}

// ---------------------------------------------------------------- the schedule

static void add_segment(struct schedule *schedule, int process, int start, int end) {
    int count = schedule->segment_count;
    if (count > 0 && schedule->segments[count - 1].process == process &&
        schedule->segments[count - 1].end == start) {
        schedule->segments[count - 1].end = end;
        return;
    }
    if ((count & (count - 1)) == 0) // the array doubles at every power of two, which is when it is full
        schedule->segments =
            resize_array(schedule->segments, count > 0 ? 2 * (size_t)count : 1, sizeof *schedule->segments);
    schedule->segments[schedule->segment_count++] = (struct segment){process, start, end};
}

static void advance_to(struct simulation *simulation, int next, struct schedule *schedule) {
    struct job *job = simulation->running;
    if (job != NULL) {
        add_segment(schedule, job->index, simulation->now, next);
        job->remaining -= next - simulation->now;
        schedule->end = next;
    }
    simulation->now = next;
}

static void measure(const struct workload *workload, struct schedule *schedule) {
    for (int i = 0; i < workload->count; i++)
        schedule->measures[i].start = -1;
    for (int i = 0; i < schedule->segment_count; i++) {
        struct measures *measures = &schedule->measures[schedule->segments[i].process];
        if (measures->start < 0)
            measures->start = schedule->segments[i].start;
        measures->finish = schedule->segments[i].end;
    }
    for (int i = 0; i < workload->count; i++) {
        struct measures *measures = &schedule->measures[i];
        measures->turnaround = measures->finish - workload->processes[i].arrival;
        measures->waiting = measures->turnaround - workload->processes[i].burst;
        measures->response = measures->start - workload->processes[i].arrival;
    }
}

// ---------------------------------------------------------------- the loop

static int compare_jobs(const void *a, const void *b) {
    const struct job *left = a, *right = b;
    if (left->process->arrival != right->process->arrival)
        return left->process->arrival < right->process->arrival ? -1 : 1;
    return left->index < right->index ? -1 : 1;
}

static void start_simulation(struct simulation *simulation, const struct workload *workload) {
    size_t count = (size_t)workload->count;
    simulation->job_count = workload->count;
    simulation->last_event = -1;
    simulation->jobs = resize_array(NULL, count, sizeof *simulation->jobs);
    simulation->ready = resize_array(NULL, count, sizeof(struct job *));
    simulation->ready_indexes = resize_array(NULL, count, sizeof *simulation->ready_indexes);
    simulation->top_level = MAXIMUM_PRIORITY;
    for (int i = 0; i < workload->count; i++) {
        const struct process *process = &workload->processes[i];
        simulation->jobs[i] = (struct job){.process = process, .index = i, .remaining = process->burst};
        simulation->top_level = earlier(simulation->top_level, process->priority);
    }
    qsort(simulation->jobs, count, sizeof *simulation->jobs, compare_jobs);
}

static void show_state(const struct simulation *simulation) {
    const struct observer *observer = simulation->observer;
    if (observer == NULL)
        return;
    for (int i = 0; i < simulation->ready_count; i++)
        simulation->ready_indexes[i] = simulation->ready[i]->index;
    observer->state(observer->context, simulation->running != NULL ? simulation->running->index : -1,
                    simulation->ready_indexes, simulation->ready_count);
}

void simulate(const struct workload *workload, const struct parameters *parameters,
              const struct observer *observer, struct schedule *schedule) {
    struct simulation simulation = {.parameters = parameters, .observer = observer};
    start_simulation(&simulation, workload);
    *schedule = (struct schedule){.segments = NULL};
    schedule->measures = resize_array(NULL, (size_t)workload->count, sizeof *schedule->measures);
    // The order of these steps is the tie-breaking rule: at one instant, those that arrive enter the queue
    // before the process whose quantum ended, and both before those that move up.
    for (int next = next_instant(&simulation); next != INT_MAX; next = next_instant(&simulation)) {
        advance_to(&simulation, next, schedule);
        admit_arrivals(&simulation);
        check_running(&simulation);
        if (parameters->policy->uses_ageing)
            apply_ageing(&simulation);
        choose(&simulation);
        show_state(&simulation);
    }
    measure(workload, schedule);
    free(simulation.jobs);
    free(simulation.ready);
    free(simulation.ready_indexes);
}

struct summary summarise(const struct workload *workload, const struct schedule *schedule) {
    long long waiting = 0, turnaround = 0, response = 0, busy = 0;
    struct summary summary = {.switches = schedule->segment_count - 1};
    for (int i = 0; i < workload->count; i++) {
        const struct measures *measures = &schedule->measures[i];
        waiting += measures->waiting;
        turnaround += measures->turnaround;
        response += measures->response;
        busy += workload->processes[i].burst;
        if (measures->waiting > summary.longest_waiting)
            summary.longest_waiting = measures->waiting;
    }
    summary.waiting = (double)waiting / workload->count;
    summary.turnaround = (double)turnaround / workload->count;
    summary.response = (double)response / workload->count;
    summary.utilisation = (double)busy / schedule->end;
    summary.throughput = (double)workload->count / schedule->end;
    summary.queue_length = (double)waiting / schedule->end;
    return summary;
}

void free_schedule(struct schedule *schedule) {
    free(schedule->segments);
    free(schedule->measures);
    *schedule = (struct schedule){.segments = NULL};
}
