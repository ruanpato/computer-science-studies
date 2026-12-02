// Second versions of the algorithms, written another way, to compare the simulator with. They keep the pages
// in plain lists and search them from end to end.
#ifndef REFERENCE_H
#define REFERENCE_H
#include "../references.h"

// The faults of "fifo", "lru", "optimal" or "clock".
int count_faults_with_lists(const struct reference_string *string, const char *policy, int frames);

// The faults of LRU with this number of frames from the distances alone: a reference is a hit when fewer than
// that many different pages were used since the last use of its page.
int count_faults_by_distance(const struct reference_string *string, int frames);

// The smallest number of faults that any choice of pages can have, found by trying every page at every fault.
// Only for strings with up to 30 different pages and a few references.
int count_fewest_faults(const struct reference_string *string, int frames);

// The faults and the mean size of the working set, with the pages of each window counted again at each
// reference.
int count_working_set_faults(const struct reference_string *string, int window, double *mean_size);

#endif
