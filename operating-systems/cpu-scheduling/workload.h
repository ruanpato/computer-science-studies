// The processes to schedule: read from a file, generated from a seed, and written back.
#ifndef WORKLOAD_H
#define WORKLOAD_H
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define NAME_SIZE 16                 // bytes of a name, with the '\0'
#define MAXIMUM_PROCESSES 10000      // in a workload
#define MAXIMUM_ARRIVAL 1000000000   // with the next one, keeps every instant within an int
#define MAXIMUM_TOTAL_BURST 10000000 // of all the processes together
#define MAXIMUM_PRIORITY 99

struct process {
    char name[NAME_SIZE];
    int arrival;  // when it enters the ready queue
    int burst;    // how long it needs the CPU
    int priority; // 0 is the most urgent
};

// The processes keep the order of the file, which decides between two that arrive together.
struct workload {
    struct process *processes;
    int count;
};

// What the generator draws from.
struct workload_recipe {
    uint64_t seed;
    int count;
    int mean_gap;   // between one arrival and the next
    int mean_burst; // at least 1
    int priorities; // each process gets a priority from 1 to this number
};

// Reads lines of "name arrival burst [priority]". When the file is wrong, it returns false and the error
// gives the line and what to change. The name of the file is used only in the error.
bool read_workload(FILE *file, const char *file_name, struct workload *workload, char *error,
                   size_t error_size);

void generate_workload(const struct workload_recipe *recipe, struct workload *workload);
void write_workload(FILE *file, const struct workload *workload);
void free_workload(struct workload *workload);

#endif
