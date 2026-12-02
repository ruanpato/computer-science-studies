// Demand paging: one loop over the references, and a table of policies that say which page leaves.
#ifndef MEMORY_H
#define MEMORY_H
#include "references.h"

#define MAXIMUM_FRAMES 1024

struct frame {
    int index;       // of the page it holds, or -1 when it is free
    int loaded;      // the reference that brought the page in
    int used;        // the last reference to the page
    bool referenced; // the bit that the hardware sets at each use, and that only the clock clears
};

struct memory {
    const struct reference_string *string;
    const int
        *next_uses; // for each reference, the next one to the same page, or the count when there is none
    struct frame *frames;
    int frame_count;
    int occupied; // the free frames are the last ones
    int hand;     // of the clock: the frame it looks at next
    int now;      // the current reference, from 0
};

// The memory keeps the same facts for every policy; a policy differs only in the frame it chooses when all of
// them are taken. Between two frames that it finds equal, it takes the one with the smaller number.
struct policy {
    const char *name;  // what --policy takes
    const char *title; // what the report shows
    const char *rule;  // one line for the help
    int (*choose_victim)(struct memory *memory);
    void (*explain)(const struct memory *memory, int victim, char *text, size_t size);
};

extern const struct policy policies[];
extern const int policy_count;

// NULL when there is no such policy.
const struct policy *find_policy(const char *name);

// What one reference did.
struct step {
    bool fault;
    int frame;    // the one that holds the page now
    int evicted;  // the number of the page that left, or -1
    char why[64]; // why that page left
};

// Who wants to follow the memory after each reference.
struct observer {
    void (*step)(void *context, const struct memory *memory, const struct step *step);
    void *context;
};

// Starts with all the frames free and returns the number of page faults. The first reference to each page is
// always one of them. The observer may be NULL.
int count_faults(const struct reference_string *string, const struct policy *policy, int frames,
                 const struct observer *observer);

// Denning's working set: the pages of the last `window` references stay in memory and the others leave, so
// the number of frames changes as the process runs.
struct working_set {
    int faults;
    double mean_size; // pages in memory after a reference, on average
    int largest_size;
};
struct working_set follow_working_set(const struct reference_string *string, int window);

#endif
