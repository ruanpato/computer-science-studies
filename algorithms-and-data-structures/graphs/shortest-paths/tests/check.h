// The smallest unit test library that helps: CHECK() counts, and a failed check prints its file, its line and
// what was expected to be true. Each file of tests has one function below, and unit_tests.cpp calls them all.
#ifndef CHECK_H
#define CHECK_H

#include <iostream>

inline int checks_passed = 0, checks_failed = 0;

#define CHECK(condition)                                                                                     \
    do {                                                                                                     \
        if (condition) {                                                                                     \
            checks_passed++;                                                                                 \
        } else {                                                                                             \
            checks_failed++;                                                                                 \
            std::cout << "FAILED  " << __FILE__ << ':' << __LINE__ << ": " << #condition << '\n';            \
        }                                                                                                    \
    } while (0)

// Whether a call throws an exception of one type.
template <typename Exception, typename Call> bool throws(Call call) {
    try {
        call();
    } catch (const Exception &) {
        return true;
    }
    return false;
}

void test_graph();
void test_graph_file();
void test_shortest_paths();
void test_topological_sort();

#endif
