// The timing comparison of the shortest-path algorithms.
#ifndef TIMING_H
#define TIMING_H

#include <cstdint>
#include <vector>

// Prints a table for sparse random graphs, one for dense ones and one for the worst case of Bellman-Ford,
// with a row for each number of vertices. Returns false when two algorithms do not agree on a cost.
bool compare_times(const std::vector<int> &sizes, std::uint64_t seed);

#endif
