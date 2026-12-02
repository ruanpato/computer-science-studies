// A second simulator, written another way, to compare the first one with: it has no events and no sorted
// queue, only a clock that ticks one unit at a time and a line that is searched from end to end.
#ifndef REFERENCE_H
#define REFERENCE_H
#include "../scheduler.h"

// Returns an array with the process that has the CPU in each unit of time, or -1 when it is idle, and stores
// its length in *end. The caller frees the array.
int *simulate_by_ticks(const struct workload *workload, const char *policy, int quantum, int ageing,
                       int *end);

#endif
