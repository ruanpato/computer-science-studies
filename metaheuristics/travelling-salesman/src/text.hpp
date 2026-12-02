// Text for the terminal: colours, numbers and tables.
#pragma once

#include <cstdint>
#include <functional>
#include <string>
#include <vector>

class Paint {
  public:
    explicit Paint(bool on) : on_(on) {}
    std::string bold(const std::string &text) const {
        return code("1", text);
    }
    std::string dim(const std::string &text) const {
        return code("2", text);
    }
    std::string red(const std::string &text) const {
        return code("31", text);
    }
    std::string green(const std::string &text) const {
        return code("32", text);
    }
    std::string yellow(const std::string &text) const {
        return code("33", text);
    }
    std::string cyan(const std::string &text) const {
        return code("36", text);
    }

  private:
    bool on_;
    std::string code(const std::string &number, const std::string &text) const {
        return on_ && !text.empty() ? "\x1b[" + number + "m" + text + "\x1b[0m" : text;
    }
};

// A whole number with commas, as in 47,176,870.
std::string thousands(std::int64_t number);

// A number with some digits after the point.
std::string fixed(double number, int digits);

// A number with commas and one digit after the point, as in 3,495.5.
std::string tenths(double number);

// How many characters a text takes, for text in UTF-8 whose characters are one column wide.
std::size_t columns(const std::string &text);

// Rows in aligned columns, two spaces apart, with a line under the header. The first columns are aligned to
// the left and the others to the right. paint gets the row, the column and the text of a cell after its width
// was measured.
std::string
table(const std::vector<std::string> &header, const std::vector<std::vector<std::string>> &rows,
      std::size_t left, const Paint &paint,
      const std::function<std::string(std::size_t, std::size_t, const std::string &)> &cell = nullptr);
