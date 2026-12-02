// Everything the simulator prints about the faults of a reference string.
#ifndef REPORT_H
#define REPORT_H
#include "memory.h"

#define MAXIMUM_VERBOSE_FRAMES 16

// The faults of every policy for each number of frames: the first row has the smallest number.
struct sweep {
    int row_count;
    int *frames;
    int *faults; // row by row, one number for each policy
};

// Goes from min_frames to the multiples of the step and ends at max_frames.
struct sweep sweep_frames(const struct reference_string *string, int min_frames, int max_frames, int step);
void free_sweep(struct sweep *sweep);

void print_faults(const struct reference_string *string, int faults);
void print_sweep(const struct reference_string *string, const struct sweep *sweep);
void plot_sweep(const struct reference_string *string, const struct sweep *sweep);

// The faults and the size of the working set for windows of 1, 2, 4 and so on, next to LRU with as many
// frames.
void print_working_sets(const struct reference_string *string);

// Prints the frames after each reference, as it happens. The trace outlives the observer.
struct verbose_trace {
    const struct policy *policy;
    int page_width;
};
struct observer show_each_reference(struct verbose_trace *trace, const struct reference_string *string,
                                    const struct policy *policy, int frames);

#endif
