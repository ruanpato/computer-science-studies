#include "check.h"

int main() {
    test_graph();
    test_graph_file();
    test_shortest_paths();
    test_topological_sort();
    std::cout << "unit tests: " << checks_passed << " checks passed, " << checks_failed << " failed.\n";
    return checks_failed == 0 ? 0 : 1;
}
