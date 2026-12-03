#include "tests.h"

int main() {
    test_maximum_flow();
    test_matching();
    test_colouring();
    std::cout << "unit tests: " << checks_passed << " checks passed, " << checks_failed << " failed.\n";
    return checks_failed == 0 ? 0 : 1;
}
