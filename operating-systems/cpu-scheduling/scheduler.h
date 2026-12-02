// The scheduling simulator: one loop of events, and a table of policies that say how the loop chooses.
#ifndef SCHEDULER_H
#define SCHEDULER_H
#include "workload.h"

// A process while it is being scheduled.
struct job {
    const struct process *process;
    int index;     // of the process in the workload
    int remaining; // how much CPU time it still needs
    int level;     // the queue it is in: its priority or, with ageing, a more urgent one
    int since;     // when it entered that queue
    int ticket;    // its place in line: each entry into a queue takes the next number
};

// The smallest key runs first. Two equal keys are decided by the ticket when by_ticket is true, and otherwise
// by the earlier arrival and then by the order of the file.
struct policy {
    const char *name;  // what --policy takes
    const char *title; // what the report shows
    const char *rule;  // one line for the help
    int (*key)(const struct job *job);
    bool by_ticket;
    bool preemptive;   // a process that arrives or moves up takes the CPU when its key is smaller
    bool uses_quantum; // a process returns to the queue after running for a quantum
    bool uses_ageing;  // a process that waited for the ageing time moves to the next more urgent queue
};

extern const struct policy policies[];
extern const int policy_count;

// NULL when there is no such policy.
const struct policy *find_policy(const char *name);

struct parameters {
    const struct policy *policy;
    int quantum; // used only by the policies that have one; at least 1
    int ageing;  // the same
};

// A stretch of time during which one process had the CPU. Two that touch belong to different processes.
struct segment {
    int process, start, end;
};

struct measures {
    int start, finish;
    int waiting;    // in the ready queue: turnaround - burst
    int turnaround; // finish - arrival
    int response;   // start - arrival
};

struct schedule {
    struct segment *segments;
    int segment_count;
    struct measures *measures; // one per process, in the order of the workload
    int end;                   // when the last process finishes
};

// Averages over the processes, and measures of the CPU from time 0 to the end of the schedule.
struct summary {
    double waiting, turnaround, response;
    int longest_waiting;
    int switches;        // how many times the CPU went from one process to another
    double utilisation;  // the part of the time the CPU was busy, from 0 to 1
    double throughput;   // processes finished per unit of time
    double queue_length; // the average number of processes in the ready queue
};

enum event { ARRIVES, FINISHES, QUANTUM_ENDS, LOSES_CPU, MOVES_UP };

// Who wants to follow the simulation as it happens. After the events of an instant comes the state they left:
// the process with the CPU, or -1, and the ready queue in the order in which the policy would choose.
struct observer {
    void (*event)(void *context, int time, enum event event, int process, bool first_of_the_instant);
    void (*state)(void *context, int running, const int *ready, int ready_count);
    void *context;
};

// The observer may be NULL. The schedule is released with free_schedule().
void simulate(const struct workload *workload, const struct parameters *parameters,
              const struct observer *observer, struct schedule *schedule);
struct summary summarise(const struct workload *workload, const struct schedule *schedule);
void free_schedule(struct schedule *schedule);

#endif
