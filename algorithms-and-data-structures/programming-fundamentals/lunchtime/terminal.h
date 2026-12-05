// Plays LunchTime in a terminal, with ncurses.
#ifndef TERMINAL_H
#define TERMINAL_H

#include <stdbool.h>

struct look {
    bool ascii; // draw only with ASCII characters
    bool colour;
};

// Returns what main() should return. If a signal ended the game, the terminal goes back to normal and the
// signal ends the program.
int play_in_terminal(struct look look);

#endif
