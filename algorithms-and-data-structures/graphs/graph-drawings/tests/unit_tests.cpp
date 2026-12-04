#include "tests.h"

int main() {
    test_search();
    test_spanning_tree();
    test_runs();
    test_drawing();
    std::cout << "unit tests: " << checks_passed << " checks passed, " << checks_failed << " failed.\n";
    return checks_failed == 0 ? 0 : 1;
}
