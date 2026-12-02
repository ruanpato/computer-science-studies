#include "console.h"
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <unistd.h>

namespace {

bool colours = false;

std::string paint(const char *code, const std::string &text) {
    return colours ? std::string("\x1B[") + code + "m" + text + "\x1B[0m" : text;
}

} // namespace

void start_colours(bool refused) {
    const char *terminal = std::getenv("TERM"), *no_color = std::getenv("NO_COLOR");
    colours = !refused && (no_color == nullptr || *no_color == '\0') && isatty(STDOUT_FILENO) != 0 &&
              terminal != nullptr && std::string(terminal) != "dumb";
}

std::string title(const std::string &text) {
    return paint("1", text);
}
std::string highlight(const std::string &text) {
    return paint("32", text);
}
std::string faint(const std::string &text) {
    return paint("90", text);
}
std::string warning(const std::string &text) {
    return paint("33", text);
}

void print_table(const std::vector<std::vector<std::string>> &rows, const std::string &alignment) {
    std::vector<std::size_t> widths(alignment.size(), 0);
    for (const auto &row : rows)
        for (std::size_t column = 0; column < row.size(); column++)
            widths[column] = std::max(widths[column], row[column].size());

    for (std::size_t number = 0; number < rows.size(); number++) {
        std::string line;
        for (std::size_t column = 0; column < rows[number].size(); column++) {
            const std::string &cell = rows[number][column];
            std::string padding(widths[column] - cell.size(), ' ');
            line += "  " + (alignment[column] == 'r' ? padding + cell : cell + padding);
        }
        line.erase(line.find_last_not_of(' ') + 1);
        std::cout << (number == 0 ? faint(line) : line) << '\n';
    }
}
