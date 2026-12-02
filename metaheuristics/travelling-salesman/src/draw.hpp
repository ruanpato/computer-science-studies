// Drawings of tours: in the terminal, with the dots of Braille characters, and as SVG.
#pragma once

#include "instance.hpp"
#include "search.hpp"

#include <string>

// The map of a tour in lines of text, at most this many characters wide. Empty for an instance without
// coordinates.
std::string draw_map(const Instance &instance, const Tour &tour, int width = 48);

// The best length over the budget, as a curve of one line: each character is a part of the budget, and its
// height is how far the length still is from the last one. The first character with a tour is the highest.
std::string draw_curve(const Result &result, std::int64_t reads, int width = 60);

// The map of a tour, with the cities and the length in the title.
std::string draw_svg(const Instance &instance, const Tour &tour, const std::string &title);
