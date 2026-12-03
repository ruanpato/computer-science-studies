// How many colours each way of colouring uses on random graphs.
#ifndef COMPARISON_H
#define COMPARISON_H

#include <cstdint>
#include <vector>

// Prints a table for graphs with few, half and most of the edges that they could have, with a row for each
// number of vertices. The counts depend on nothing but the seed. Returns false when DSATUR or a greedy order
// uses fewer colours than the exact search, which is run up to EXACT_SIZE vertices.
constexpr int EXACT_SIZE = 50;
bool compare_colourings(const std::vector<int> &sizes, std::uint64_t seed);

#endif
