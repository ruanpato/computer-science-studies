// The tests of this work. The checks and throws() are those of ../shortest-paths.
#ifndef TESTS_H
#define TESTS_H

#include "check.h"
#include "graph_file.h"
#include <sstream>

inline Graph graph_of(const std::string &text) {
    std::istringstream input(text);
    return read_graph(input, "test");
}

void test_maximum_flow();
void test_matching();
void test_colouring();

#endif
