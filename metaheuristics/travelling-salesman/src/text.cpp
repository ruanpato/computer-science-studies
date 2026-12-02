#include "text.hpp"

#include <algorithm>
#include <cstdio>

std::string thousands(std::int64_t number) {
    std::string out = std::to_string(number);
    const int first = number < 0 ? 1 : 0;
    for (int i = static_cast<int>(out.size()) - 3; i > first; i -= 3)
        out.insert(i, ",");
    return out;
}

std::string fixed(double number, int digits) {
    char buffer[64];
    std::snprintf(buffer, sizeof buffer, "%.*f", digits, number);
    return buffer;
}

std::string tenths(double number) {
    const std::int64_t value = static_cast<std::int64_t>(number * 10 + 0.5);
    return thousands(value / 10) + "." + std::to_string(value % 10);
}

std::size_t columns(const std::string &text) {
    return std::count_if(text.begin(), text.end(), [](char c) { return (c & 0xc0) != 0x80; });
}

std::string table(const std::vector<std::string> &header, const std::vector<std::vector<std::string>> &rows,
                  std::size_t left, const Paint &paint,
                  const std::function<std::string(std::size_t, std::size_t, const std::string &)> &cell) {
    std::vector<std::size_t> widths;
    for (const std::string &title : header)
        widths.push_back(columns(title));
    for (const auto &row : rows) {
        for (std::size_t c = 0; c < row.size(); c++)
            widths[c] = std::max(widths[c], columns(row[c]));
    }
    std::string out;
    const auto line = [&](const std::vector<std::string> &row, const auto &colour) {
        std::string text;
        for (std::size_t c = 0; c < row.size(); c++) {
            const std::string space(widths[c] - columns(row[c]), ' ');
            text += "  " + (c < left ? colour(c, row[c]) + space : space + colour(c, row[c]));
        }
        text.erase(text.find_last_not_of(' ') + 1);
        out += text + "\n";
    };
    line(header, [&](std::size_t, const std::string &text) { return paint.bold(text); });
    out += "  ";
    for (std::size_t c = 0; c < widths.size(); c++) {
        for (std::size_t i = 0; i < widths[c] + (c + 1 < widths.size() ? 2 : 0); i++)
            out += "─";
    }
    out += "\n";
    for (std::size_t r = 0; r < rows.size(); r++)
        line(rows[r], [&](std::size_t c, const std::string &text) { return cell ? cell(r, c, text) : text; });
    return out;
}
