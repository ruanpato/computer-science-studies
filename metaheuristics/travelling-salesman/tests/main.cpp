// Runs every test and prints the sentence of each one. With an argument, only those whose sentence contains
// it.
#include "check.hpp"

#include <chrono>

std::vector<Test> &tests() {
    static std::vector<Test> all;
    return all;
}

int &failures() {
    static int count = 0;
    return count;
}

std::string &skipped() {
    static std::string reason;
    return reason;
}

int main(int argc, char **argv) {
    int failed = 0, run = 0, left = 0;
    for (const Test &test : tests()) {
        if (argc > 1 && !contains(test.sentence, argv[1]))
            continue;
        const int before = failures();
        skipped().clear();
        const auto start = std::chrono::steady_clock::now();
        try {
            test.body();
        } catch (const std::exception &error) {
            failures()++;
            std::cout << "    threw: " << error.what() << "\n";
        }
        if (!skipped().empty()) {
            std::cout << "skip  " << test.sentence << ": " << skipped() << "\n";
            left++;
            continue;
        }
        run++;
        const bool good = failures() == before;
        failed += !good;
        const std::chrono::duration<double> time = std::chrono::steady_clock::now() - start;
        std::cout << (good ? "ok    " : "FAIL  ") << test.sentence;
        if (time.count() > 1)
            std::cout << " (" << static_cast<int>(time.count() + 0.5) << " s)";
        std::cout << std::endl;
    }
    std::cout << run - failed << " of " << run << " tests passed"
              << (left > 0 ? ", " + std::to_string(left) + " skipped" : "") << "\n";
    return failed == 0 && run > 0 ? 0 : 1;
}
