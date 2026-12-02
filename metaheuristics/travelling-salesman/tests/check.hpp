// A small test runner. TEST("what it shows") { ... } declares a test, and CHECK(condition) << "more"; fails
// it.
#pragma once

#include <iostream>
#include <sstream>
#include <string>
#include <vector>

struct Test {
    std::string sentence;
    void (*body)();
};

std::vector<Test> &tests();
int &failures();

// Says why a test could not run. The test should return after it.
std::string &skipped();

struct Register {
    Register(const std::string &sentence, void (*body)()) {
        tests().push_back({sentence, body});
    }
};

// Prints where a check failed, with what is written to it.
class Failure {
  public:
    Failure(const char *file, int line, const char *condition) {
        failures()++;
        text_ << file << ":" << line << ": " << condition;
    }
    ~Failure() {
        std::cout << "    " << text_.str() << "\n";
    }
    template <typename T> Failure &operator<<(const T &value) {
        text_ << " " << value;
        return *this;
    }

  private:
    std::ostringstream text_;
};

#define TEST_JOIN_(a, b) a##b
#define TEST_JOIN(a, b) TEST_JOIN_(a, b)
#define TEST(sentence)                                                                                       \
    static void TEST_JOIN(test_, __LINE__)();                                                                \
    static const Register TEST_JOIN(register_, __LINE__)(sentence, TEST_JOIN(test_, __LINE__));              \
    static void TEST_JOIN(test_, __LINE__)()

#define CHECK(condition)                                                                                     \
    if (condition) {                                                                                         \
    } else                                                                                                   \
        Failure(__FILE__, __LINE__, #condition)

// The message of the exception that an expression throws, or "" when it throws none.
template <typename Action> std::string message_of(Action action) {
    try {
        action();
    } catch (const std::exception &error) {
        return error.what();
    }
    return "";
}

inline bool contains(const std::string &text, const std::string &part) {
    return text.find(part) != std::string::npos;
}
