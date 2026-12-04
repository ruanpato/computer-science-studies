/* Tables and charts of the measurements, with what follows from them. */
#ifndef REPORT_H
#define REPORT_H

#include <stdbool.h>

#include "measurement.h"

/* How many times the work per second of the sequential row `base` a row has. With the same size in both, that
   is the time of the sequential program over that of the other one. compute_only does not count the copies of
   MPI. */
double measured_speedup(const measurement *base, const measurement *m, bool compute_only);

/* The speedup that the counts of the work allow, if every worker were as fast as the sequential program and
   nothing else took time. */
double work_limit(const measurement *base, const measurement *m);

/* Prints every study that is there, in the order of the rows. */
void print_report(const measurements *all, bool colours);

/* Writes the charts of the studies `strong` and `weak` into a folder, as SVG, and prints their names. Returns
   false after a message. */
bool write_charts(const measurements *all, const char *folder);

#endif
