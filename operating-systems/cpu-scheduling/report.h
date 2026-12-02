// Everything the simulator prints about a schedule.
#ifndef REPORT_H
#define REPORT_H
#include "scheduler.h"

#define MAXIMUM_ROWS 40 // the chart and the table of processes are skipped in larger workloads

// The chart has one row per process. A column stands for one unit of time or more, so that the chart fits in
// the width, which is the number of columns after the names.
void print_chart(const struct workload *workload, const struct schedule *schedule, int width);

// The processes in the order in which they had the CPU, with the instants of the changes.
void print_sequence(const struct workload *workload, const struct schedule *schedule, int width);

void print_measures(const struct workload *workload, const struct schedule *schedule);
void print_cpu_summary(const struct workload *workload, const struct schedule *schedule);
void print_csv(const struct workload *workload, const struct schedule *schedule);

// Prints each instant of the simulation as it happens.
struct observer explain_to_terminal(struct workload *workload);

// One row per run, with the best value of each column marked.
struct comparison_row {
    char label[64];
    struct summary summary;
};
void print_comparison(const struct comparison_row *rows, int count);

#endif
