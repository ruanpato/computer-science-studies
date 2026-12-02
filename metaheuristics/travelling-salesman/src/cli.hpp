// The command line of tsp.
#pragma once

#include <iosfwd>
#include <string>
#include <vector>

struct Terminal {
    std::ostream &out;
    std::ostream &err;
    bool colour;   // colours are wanted; --no-color still turns them off
    bool animated; // the cursor can move, so that --watch draws over itself
};

// Exit statuses.
constexpr int exit_ok = 0;
constexpr int exit_error = 2;

// Runs tsp with the arguments after its name and returns the exit status.
int run_command(const std::vector<std::string> &arguments, const Terminal &terminal);

// Plays every step of the tour of the commands. Returns exit_error at the first step whose output is not what
// the step describes.
int run_demo(const Terminal &terminal);
