// Colours and tables for the terminal.
#ifndef CONSOLE_H
#define CONSOLE_H

#include <string>
#include <vector>

// Turns the colours on when the output is a terminal that is not a dumb one, unless they are refused, by the
// caller or by the NO_COLOR variable.
void start_colours(bool refused);

// The text in a colour, or as it is when the colours are off.
std::string title(const std::string &text);
std::string highlight(const std::string &text);
std::string faint(const std::string &text);
std::string warning(const std::string &text);

// Prints rows of cells with the columns aligned: to the left, or to the right for the letters r of
// `alignment`. The first row is the header.
void print_table(const std::vector<std::vector<std::string>> &rows, const std::string &alignment);

#endif
